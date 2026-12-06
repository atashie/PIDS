# W4b-3b pre-registration — refine on flag (M50) and a host-abort rung (M51), then W4b-3's screen again

**Date:** 2026-12-02, registered before any build or run of this package.

**Decision.** Arik, 2026-12-02: "Refine on flag". W4b-3-diag (record `validation/sanity/W4b-3-diag_flags__2026-12-02.md`) found that every
first flagged chunk of W4b-3's screen converges when its interval runs as two prescribed sub-chunks under G2r's rules (B2), and that A1's
host abort goes away at a looser host tolerance. This package makes refinement a registered rule of the coupler (M50), adds a host-abort
rung (M51), checks that the two leave G2r unchanged where they do not trigger, and then repeats W4b-3's screen and, where it allows,
W4b-3's stage B.

**Parents.**
- W4b-3 (prereg `docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md` with §11–§14; record `validation/sanity/W4b-3_transfer_rungs__2026-12-01.md`
  with its §11 integration): G2r, the screen (A0a, A0b, A1–A4, S1–S5), the reference chains (A-R), the proceed rule, stage B and its
  criteria, the readers and their repairs.
- W4b-3-diag (prereg `docs/plans/2026-12-01-W4b-3-diag-flags-prereg.md`; record above with its §9 integration): B2, B4, C1, gate I.
- W4b-2d (M47: its contract refuses `on_limit` "halve", `coupler.py:466`), W4b-2g (G2, M49), W4b-1d-tol and W4b-2k / W4b-2m (the host
  tolerance behind G2r's ×0.001).

**Status:** DRAFT FOR REVIEW when committed (`af4d04a`). **Amended 2026-12-02** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Amended again 2026-12-02** on Codex's second prereg review (§12; "Amend again before building"); where §12 and §11 differ, §12 governs. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
(tests first), B, stage A, SA, stage B (V8 only, where SA allows), the readings, the record, Codex's landed review, Arik's call.

## 0. What is known before this registration

- **W4b-3-diag B2:** A1 chunk 15, A2 chunk 44 and A3 chunk 32, each run as two base-unit halves from its checkpoint under G2r's rules,
  converge in 4–5 iterates per half (heads and the M47 capture). B1 (32 evaluations) did not resolve A3's chunk 32.
- **W4b-3-diag B4 and C1:** A1's chunk 20 completes in the coupled run at host_tol_factor 0.1 (converged) and 1 (flagged); the first
  failed native deck of that chunk completes at ResidualTol 1e-7 and 1e-6, and fails at 1e-9 and 1e-8.
- **Only first flags were replayed.** A2's flags 50–52 and A3's flags 41–92 (90–92 capture-limited) are archive readings only.
- **The references (W4b-3 A-R):** 8 of 10 stand at 1e-7; the RC clay wet and FO clay wet chains are incomplete. Under W4b-3's
  whole-rung rule, **V4 cannot proceed** while a V4 reference does not stand, whatever its screen reads.
- **G2's FO run** (A0's reference) had no flagged chunk and no native failure (W4b-3 A0a: flagged none; native failures 0).

## 1. The changes

### 1-1 M50, refine on flag (the coupler)

A new `on_limit` value, "refine", with `max_refine` 2, allowed under M47 (the "halve" refusal stays).
- **The trigger:** an attempt of length L at depth d ends without converging (head residual > 1, or the M47 capture residual > 1e-7 m³).
- **When d < max_refine:** the chunk start is restored — the sub-models, the drywells' exchange state and the host snapshot, as the
  failure path restores them (`coupler.py:2334-2339`); nothing of the attempt is booked. L is split into two base-unit halves L1 + L2
  (L1 takes the extra unit when L is odd). L1 runs next at depth d + 1; L2 goes to the front of a **forced queue** at depth d + 1.
- **When d = max_refine:** the attempt is booked flagged, as G2r books it today.
- **After each commit,** the next chunk is the front of the forced queue (with its depth) when the queue is not empty; otherwise the
  adaptive rule chooses it at depth 0. So the sub-chunks tile the flagged interval exactly, and the rule resumes after it.
- **Everything else is G2r's:** the M47 plan per attempt, M49's pieces per chunk, the M41′ controls from each chunk's own length, the
  checkpoints at each chunk start, `stop_flagged` 3 counting booked flags only.
- **Recorded:** per chunk its depth, and per refinement the flagged attempt's trajectory (its iterate records stay in the stream with an
  attempt index, not booked).

### 1-2 M51, the host-abort rung (the host)

- A ParFlow abort inside a native run (pftools' `SystemExit`, "Problem solved" missing) is caught in the host's ladder and counts as that
  rung's failure; the ladder moves on to its next rung.
- After rung 3 (MaxConvergenceFailures 9), **rung 4** runs the phase at ResidualTol × 100 (with G2r's factor 0.001: 1e-7), nothing else
  changed. A phase that fails rung 4 raises "stalled on every ladder rung", as today.
- **Recorded:** every caught abort and every rung-4 run, with its deck name.

**G3** = G2r with `on_limit` "refine", `max_refine` 2 and M51. Nothing else changes.

## 2. The build's gates for the mechanism

- **T (mock tests, before the code):** the trigger (heads and capture); the halves tile L on the base unit; the forced queue's order and
  depths; the depth limit; the restore at a refinement (sub-models, drywell exchange, host); a run with no flag equals G2r's bit for bit; a
  mock host whose native run raises `SystemExit` reaches rung 4 at ×100, and a host with no failure never runs rung 4.
- **N50, native, at B:** W4b-3-diag's three first flags (A1 15, A2 44, A3 32) run from their checkpoints under G3 on the archived dt.
  Gate: each flags at depth 0, refines, and its two committed halves equal W4b-3-diag's B2 replay of the same chunk on every iterate
  record, native deck, pressure file and the end state (W4b-3-diag's gate I contract, §11-4 there, with its landed-review fixes).
- **N0, native, at B:** W4b-3-diag's B0 replays (the same three chunks) under G2r still equal W4b-3's archive (the code change is inert
  when `on_limit` is "flag").
- **N51, native, at B (reported, not a gate):** A1's chunk 20 from `c0021.npz` under G3: whether it completes, which rungs ran, and
  whether a refinement or rung 4 was used.

## 3. Stage A — W4b-3's screen under G3

W4b-3's stage A as amended (§11–§14 there) and integrated (its record §11), with G3 in place of G2r:
- **A0a:** G3 on C_id's schedule against G2, W4b-3's frozen-schema identity with the repaired readers. With no flag and no native failure
  in G2's run, M50 and M51 do not trigger, so the identity must hold bit for bit.
- **A0b:** G3 on the adaptive rule against G2 and D160 on the frozen 1,640 keys, W4b-3's thresholds (2.606604330443991 b, 109).
- **A4** (FO loam dry), **A2** (RC loam dry), **A3** (RC clay dry), **A1** (V8 open): S1–S5 as in W4b-3, each with its matched control.
- **The references:** W4b-3's ten A-R chain records are reused, bound by their digests, and not rerun (they do not depend on the coupled
  configuration).
- **Reported for every arm:** the number of refined intervals, their depths, the booked flags, the caught aborts and the rung-4 runs.
- **SA:** W4b-3's whole-rung proceed table. V4 reads "not run (reference)" when its screens pass, because two V4 references do not stand.

## 4. Stage B — V8 only

Only when SA lets V8 proceed: V8 blocked at L1, V8 open and blocked at L2, under G3, with their matched controls; A1 is V8 open at L1.
W4b-3's criteria (the ratio, S_eq, the blocked gain) at L1 and L2, with W4b-3's §12-4 order (not readable, chunk-sensitive, numerically
unresolved, pass or fail). V4 is not run.

## 5. Predictions (registered; separate from the readings)

| | prediction | scoring |
|---|---|---|
| P1 | A0a and A0b pass | hit if both pass; miss if either is read and fails; unscored if either is not read |
| P2 | N50 passes for all three chunks | hit / miss on the gate; unscored if a chunk cannot run |
| P3 | A4 and A2 pass S1–S5 | hit if both pass; miss if either is read and fails |
| P4 | A3 fails S1–S5 | hit if read and failing; miss if it passes |
| P5 | A1 passes S1–S5 | hit / miss; unscored if not read |
| P6 | V8 proceeds; at L1 and L2 the ratio passes and S_eq fails (W4b-3's P7) | unscored if V8 does not proceed or a criterion is not readable |
| P7 | in A1 and A2, at most 10 % of the booked chunks come from a refinement | hit / miss on the reported counts |

## 6. What is built (tests first)

- **The coupler:** M50 (`on_limit` "refine", `max_refine`, the forced queue, the restore, the records). **The host:** M51 (the caught
  abort, rung 4, the records). Mock tests before each; W4b-2d's, W4b-2g's and the coupler's existing tests unchanged and passing.
- **The driver** `parflow/cases/w4b3b.py`: W4b-3's stages with G3, the reused references, N50 / N0 / N51 at B, and W4b-3's and
  W4b-3-diag's integration fixes (traced inputs with strict digests, fail-closed exits, the gates' required evidence, git checks per
  commit, exclusive records).
- **B:** the package's tests, the network suite (the coupler and host change) and the cases suite; the source closure and the manifest;
  N0, N50 and N51.

## 7. Order, costs and conduct

**Order:** B (tests, suites, N0, N50, N51) → A0a → A0b → A4 → A2 → A3 → A1 → SA (stage A's record written once and committed) → B2
(the stage B binding) → stage B (V8 only) → E → S → the record → Codex's landed review → Arik's call.

**Costs:** B about 3 h (the network suite 2.5 h; N0, N50, N51 about 15 min). Stage A about 8–15 h (W4b-3's caps: A0a / A0b 75 min,
A4 3 h, A2 / A3 6 h, A1 2 h; refinements add chunks). Stage B about 8 h. **Allowances:** stage A 20 h, stage B 20 h of native runs.

**Conduct:** as in W4b-3 §7: every launch gated on AC in its own command (a battery launch needs a logged deviation and Arik's
authorization); long jobs under `caffeinate -s -i`; tests before code; no closure edit during B, a run or a test run; no commit between
B and SA except deviations; deviations logged before the affected reading; a continuation after a failure needs Arik's call; records
written once; a fresh archive `~/parflow-runs/w4b3b/`; a Codex run awaited by its sentinel file.

## 8. Out of scope

- The wet-clay references and so V4's stage B (a later package, Arik's call).
- A3's oscillation on the drywell's fill as a study of its own.
- Any other change to G2r (the iteration cap, the relaxation, the contact, the host tolerance outside rung 4).
- Adopting G3 as the coarse-run default (Arik's call after this package).

## 9. Limits (what this does not establish)

- **Refinement's cost and reach.** M50 adds chunks where flags occur; it is tested on these screen runs only.
- **The physics.** A converged refined chunk is a numerical result, not a validation of the contact pathways or the storage law (W4b-3 §9).
- **G2's accuracy.** A0 ties G3 to G2 on the FO window; G2 is not converged.
- **V4.** Not run in this package (§8).
- **L1 and L2 only**, these constructions, initial states and forcing.

## 10. Deviations

None.

## 11. Amendments before the build (Codex's prereg review, 2026-12-02)

The review: `validation/sanity/W4b-3b_prereg_critical_review__2026-12-02.md` (untracked; sha256 c88286b1...; "Amend before building").
Where this section and the text above differ, this section governs.

### 11-0 Disclosure, and a latent host defect

The review rebuilt archived evidence only (G2's 639-deck census: no flag and no incomplete solve, but early dumps and dump retries;
the eight standing A-R readings; W4b-3-diag's identity comparisons). It ran no G3 code, which does not exist yet.

**The host's `restore` aliases its snapshot** (`parflow_host.py:893`): it binds `removed` and `inflow` to the snapshot's arrays, and the
next native run overwrites them in place (`:1032-1033`, `:1156-1157`). I checked the archived runs' exposure: every read of
`host.removed` (`coupler.py:1794-1796`, `:1927`) and of the piece meters follows a run's overwrite, so no archived value was read stale.
It is a latent defect. The build fixes it first (copies on restore; tests first) and N0 must show the archived G2r results unchanged.

### 11-1 M50's transaction (finding 1)

- **Unchanged until a child commits:** the time, the network volumes, the incoming signed M47 carry and `_m47_carry`, the pending volumes,
  the exchange and overflow rates, `q_hat` and `q_prev`, the cumulative books and every series' length. A test checks each of them.
- **Restored at a refinement:** every wet and dry sub-model's state (with its step controller), every drywell's `E`, and the host from
  an **immutable snapshot**: pressure, saturation, pond, `removed`, `inflow`, `vconv`, `ic`, `dt0`, the clock and the chunk index, all
  copied on restore. The host's rows, attempts, piece rows and dump near-misses are cut back to the snapshot's lengths; the discarded rows
  go to `rejected_rows` with the reason "refine".
- **Set new for each child:** its M47 plan and first delivery (from its own start and length), its interface guess (V_mid and Psi from
  its start state), its Aitken history, `_m47_iter` = None, and its M49 pieces (the host splits the child's own length).
- **Booked only for committed children:** M43's paths, M40's marches and every series row. The discarded parent's sub-model marches go
  to M40's other-work log with the role "refine".
- **Why "refine" is not "halve":** M47's contract keeps a chunk's length fixed inside its loop; the old halving also skipped the
  drywell restore and left the remainder to the adaptive rule. In M50 each child is an ordinary chunk with a fixed length, the
  transaction restores the drywell, and the forced queue runs the remainder.

### 11-2 The scheduler and restarts (finding 2)

- **Indices:** the parent index (the adaptive rule's or the schedule's interval), the committed-chunk index (checkpoints, the host's chunk
  counter), a unique attempt id, and the depth. With `schedule=`, the cursor moves once per parent, not per commit.
- **Checkpoints** add the forced queue (each entry's length, depth and parent id), the schedule cursor and the current depth. A checkpoint
  without them (every W4b-3 and W4b-3-diag checkpoint) restarts with an empty queue, cursor 0 and depth 0. A parent and its first child
  start from the same state; the checkpoint for that start is written once, and a test shows the two states equal.
- **Legal parents only:** a prescribed schedule's entries must not straddle a rain switch (checked like the adaptive rule's switches). No
  adaptive adjustment and no `min_chunk_frac` sliver rule apply inside a forced interval. `q_hat` and `q_prev` update after each committed
  child; the adaptive rule resumes from them.
- **Unsplittable:** an attempt is refined only if each child is at least `max(dt_h_min, drain_pieces × the base unit)`; otherwise it is
  booked flagged.
- **Child lengths:** integer base units, the first child taking the extra unit, each converted as `round(units × 1e-6, 6)` (W4b-3-diag's
  `subchunks`), so that the children equal B2's lengths bit for bit (A1: 0.001562 + 0.001561).

### 11-3 N50's comparison contract (finding 3)

For each of A1 15, A2 44 and A3 32, run from the W4b-3 checkpoint under G3 on the archived dt:
- **The discarded parent:** its eight evaluations equal W4b-3's archived chunk (B0's records) on every scientific field. Then exactly two
  children follow at depth 1, both converged and unflagged, and the forced queue is empty after the second.
- **Each child's evaluations** (A1 and A2: 5 + 5; A3: 4 + 4) equal W4b-3-diag's B2 evaluations on every field, with these mappings only:
  the record's chunk index and attempt id; the host's run names, mapped by (chunk, restore offset, piece, ladder attempt, dump retry); the
  host's `rejections` counter.
- **Natives:** each child's complete native inventory (with retries) equals B2's after the run-name map. Each deck's keys are equal after
  mapping the deck's own name and its initial-pressure file name. The referenced inputs, the pressure outputs and the step tables are
  equal byte for byte.
- **States:** the state after child 1 and after child 2 equal B2's checkpoints on the scientific state: the sub-models with their step
  controllers, the drywells, the carry, `dt0`, the exchange and overflow rates, `q_hat` and `q_prev`. Exempt as bookkeeping: the host's
  row, attempt and restore counters, its rejected rows and reasons, and `vconv`.
- **The next proposal:** the adaptive rule's next length from the end state equals the one from B2's end state.

### 11-4 M51, narrowly (findings 4, 6)

- **An explicit host option** (`abort_rung`), off by default, on in G3, and forwarded to the matched controls. With it off, the host is
  unchanged (N0).
- **What is caught:** only a `SystemExit` raised by `r.run` for this deck, and only when this deck's own outputs show an eligible solver
  failure: its KINSOL log records failed solves and its `.out.txt` lacks "Problem solved". A validation exit, a missing output, or any
  other exit is re-raised. The code and the evidence are recorded.
- **The caught deck:** its partial outputs stay under its own name; it never becomes an initial condition; its row is not booked. An
  abort during a dump retry ends that rung (no further retries at it).
- **Rung 4:** ResidualTol = 100 × `cfg.tol` × the host's tolerance factor (1e-7 under G3); the initial step is the baseline's (the
  carried step, clamped as rung 0); MaxConvergenceFailures is the baseline's (3); its own dump-retry counter (up to 3); nothing carries
  into later phases (each phase starts at rung 0).
- **Exhaustion:** a phase that fails rung 4 raises "stalled on every ladder rung", and the existing failure path rolls back the whole M49
  chunk. M50 does not refine on a host stall in this package.
- **Records:** per piece and per attempt (in the piece rows, not only in the aggregate row): the rung, every caught abort with its deck
  and evidence, and every rung-4 run.
- **Evidence and its limit:** C1 supports trying 1e-7 on the first failed deck; it does not test the terminal deck or a fallback used
  only after the other rungs fail. N51 reports what the policy does on A1's chunk 20.

### 11-5 A0a's comparison projection (finding 5)

A0a passes in two steps:
1. **G3's activity is zero:** the header shows G3's policy (`on_limit` "refine", `max_refine` 2, `abort_rung` on); every chunk has depth
   0; the forced queue stays empty; there is no "refine" restore, no caught abort and no rung-4 run.
2. **W4b-3's frozen-schema identity**, with exactly these exemptions added: the header's `feedback.on_limit` and `feedback.max_refine`, the
   host's `abort_rung` setting, and the new lineage fields when they hold their no-trigger values (depth 0, parent none, disposition
   "committed"). Everything else is compared exactly, including G2's early dumps and dump retries.

A mock no-trigger test covers both steps.

### 11-6 Lineage, the reader and the accounting (finding 7)

- Each iterate record carries its parent id, depth, a unique attempt id and its disposition ("committed" or "discarded (refine)").
- The stream reader returns committed attempts as `records` and discarded ones apart as `discarded`. S2, the M47 and M49 audits, the M40
  reconciliation, the meters and the native counts read committed attempts only.
- The costs (wall time, native runs, M40 work) include the discarded work and report it apart.
- Tests: a nested refinement, a child interrupted by a failure, an incomplete stream.

### 11-7 The predictions' scoring (finding 8)

The outcome of a reading is one of: read and passed; read and failed (a model failure inside a run counts here); censored (a deadline or
the allowance); a crash (infrastructure or binding: the sequence stops); not attempted.

| | prediction | hit | miss | unscored |
|---|---|---|---|---|
| P1 | A0a and A0b pass | both read and passed | either read and failed | otherwise |
| P2 | N50 passes for all three chunks | all three ran and passed | any ran and failed (a child flag, a mismatch or a model failure included) | a chunk could not run (infrastructure) |
| P3 | A4 and A2 pass S1–S5 | both read and passed | either read and failed | otherwise |
| P4 | A3 fails S1–S5 | read and failed | read and passed | otherwise |
| P5 | A1 passes S1–S5 | read and passed | read and failed | otherwise |
| P6a | V8 proceeds at SA | SA's V8 row "proceeds" | any other V8 row | SA not written |
| P6b | (if V8 proceeds) at L1 and L2 the ratio passes and S_eq fails | all four outcomes as predicted | any of the four otherwise (chunk-sensitive or numerically unresolved included) | V8 did not proceed, or a criterion is "not readable" |
| P7 | in each of A1 and A2, at most 10 % of the committed chunks have depth > 0 | both arms complete and ≤ 10 % | either arm complete and > 10 % | otherwise (an incomplete arm's prefix is reported) |

P3–P5 are forecasts: the later flags and the rest of each run were not replayed.

### 11-8 The binding (finding 9)

- **Bound and verified on consumption and after:** the reused A-R records, their baseline series, tightened decks, restart dependencies,
  outputs and reconstruction inputs (the W4b-3 attempt-2 A-R directories and the reference archives they read); W4b-3-diag's B0 and B2
  directories (the N0 and N50 comparators), with their complete native inventories and the files required present or absent; the W4b-3
  checkpoints and parent records the gates start from.
- **Frozen before the native gates;** N0, N50 and N51's outputs are bound in B's record before B can pass. The W4b-3 and W4b-3-diag
  binding rules apply (traced inputs with strict digests, fail-closed exits, git checks per commit, exclusive records).

### 11-9 Costs, deadlines and stopping (finding 10)

- **B's native gates:** N0 (three replays), N50 (three runs, each a discarded parent plus two children; up to seven attempts per parent at
  depth 2 before host retries) and N51 (one run); a 30-minute deadline each and a 2 h allowance of their own.
- **Stage A:** W4b-3's caps (A0a and A0b 75 min, A4 3 h, A2 and A3 6 h, A1 2 h; 19.5 h in all) within a 20 h allowance; each run's
  deadline is the smaller of its cap and the allowance left; refinement work counts inside the run's cap. **The FO meter stages** (M2 for
  A0a, A0b and A4) are kept, with their 30-minute deadlines, outside the allowance.
- **Stage B:** V8 L1 blocked 2 h, L2 open and blocked 4 h each, within a 12 h allowance.
- **Every discarded evaluation** counts in the wall, native and M40 costs.
- **Stopping:** a negative screen reading continues the sequence; a crash or a binding refusal stops it for Arik's call; N51's numerical
  failure is a reading; a missing or failed N0 or N50 fails B, and stage A does not run.

### 11-10 V4's precedence (finding 11)

V4 reads "not run (reference)" only when A0 and every V4 screen (A2, A3, A4) pass. With a failing V4 screen it reads "not run (screen)",
and the two reference blockers are reported beside it. §8's "V4 is not run" means V4's stage B is not run; A2–A4 are V4's screen runs.
For V8, the realized schedules, depths and rung-4 use are reported at both levels, so that L1 against L2 reads as the sensitivity of the
whole G3 policy.

## 12. Amendments before the build (Codex's second prereg review, 2026-12-02)

The review: `validation/sanity/W4b-3b_prereg_critical_review2__2026-12-02.md` (untracked; sha256 503e061e...; "Amend again before
building"; findings 6, 9, 10 and 11 resolved, the other seven partly). Where this section and §11 differ, this section governs.

### 12-1 Checkpoints: written for diagnosis, continuation refused (finding 1)

- **The boundary:** checkpoint `c<j+1>` is written once, at the start of committed chunk j, before its interval is chosen (as today). It
  records the forced queue **including** the interval about to run when that interval is forced, the schedule cursor (parents consumed),
  the depth, the parent and attempt ids, the next ids and the stop rule's run of consecutive flags.
- **A parent and its first child** share one start state. No second checkpoint is written for the child: no chunk has committed between
  them.
- **Continuation from a G3 checkpoint is refused** in this package: a start whose checkpoint holds refinement metadata (a metadata block or
  a non-empty queue) raises an error. This package needs only fresh runs and fresh starts from W4b-3's checkpoints, which hold no
  metadata. Those starts begin with an empty queue, cursor 0, depth 0, new ids and a stop-rule run of 0. With `schedule=`, the cursor counts
  the parents of the given schedule, which covers the remaining duration (as today's validation requires).
- **Refused:** `on_limit` "refine" with `chunk_controls=` (M44), and malformed refinement metadata.

### 12-2 N50's projection (finding 3)

- **Lineage:** the G3 records' lineage fields are checked first, then dropped for the comparison. The parent's evaluations have depth 0
  and disposition "discarded (refine)"; each child's evaluations have depth 1, the parent's id, and disposition "committed".
- **Generated names, one bijection:** the host's restore counter continues within a chunk, so the first child's names carry a restore
  offset. It must be exactly **8** for each of the three chunks: the parent's 7 feedback restores and the refinement's 1. The map is
  `c<k>r<n+8>p<i>a<a>[d<m>]` ↔ `c<k>[r<n>]p<i>a<a>[d<m>]` and `src<k>r<n+8>p<i>` ↔ `src<k>[r<n>]p<i>`, keeping the piece, the ladder
  attempt and the dump retry. It applies to every reference: the record's `host.run_name`, the deck keys that name files (the deck's own
  name, the initial pressure, `Solver.EvapTrans.FileName`), the host rows' `name` and `source_file`, the rows' `rejections` (offset 8),
  and the checkpoint after child 1 (`ic`). The second child is a new chunk; its counter starts at 0, so its names equal B2's with no
  mapping.
- **Negative tests:** a changed scientific field, a restore offset other than 8, and a missing or extra native file each fail.
- **The continuation check:** the adaptive rule's next length from each end state is computed with the original run's horizon and
  switches (the case's t_end and rain schedule). It must equal B2's (about 0.003122, 0.003472 and 0.003472 d).
- The parent's eight evaluations are compared with B0's on the scientific fields; its terminal disposition is checked apart.

### 12-3 A0a's projection, enumerated (finding 5)

After verifying zero activity (§11-5 step 1), these and only these are projected out; each is first checked to hold its no-trigger value:
- **Header:** `feedback.on_limit`, `feedback.max_refine`, the host's `abort_rung`.
- **Records and events:** the lineage fields (depth 0, parent none, the attempt id, disposition "committed"). No `attempt_discard` event
  may occur.
- **Checkpoints:** the refinement metadata block (an empty queue, the cursor equal to the chunk index on C_id's schedule, depth 0, the
  ids, the stop-rule count).
- **Arrays:** M40's `other:refine_*` names and columns, which must be all zero.

Every other header field, record field, checkpoint key, array, native deck, pressure file, step table and dump retry is compared exactly.

### 12-4 M51's classification (finding 4)

With `abort_rung` on, the host runs `r.validate()` itself and records its error count, then runs `r.run(..., skip_validation=True)`. A
`SystemExit` from that run is eligible for rung handling only when all of these hold:
1. the validation error count is 0;
2. the exit code is 1 (pftools' execution failure);
3. the deck's evidence files exist: its `.out.txt` and its KINSOL log ("missing output" means a missing evidence file; the endpoint dump
   is expected to be absent after an abort);
4. the terminal solver failure holds: the KINSOL log's last return code is a failure code, and the `.out.txt` lacks "Problem solved".

Anything else is re-raised. Tests: a validation failure together with a solver failure; missing evidence; an unrelated exit (another code,
a message string); and a failure in piece 1 after piece 0 succeeded. The archived terminal deck `c0020r1p0a3d1` meets the predicate (17
KINSOL failures, last return code 3, no "Problem solved").

### 12-5 Provisional attempts and a persistent work log (finding 7)

- **Every attempt is provisional** until an explicit terminal event: `chunk_commit` (committed) or the new `attempt_discard` with its
  reason ("refine"). An attempt without a terminal event stays `partial`.
- **A persistent native-work log** on the host, append-only and never cut back by a restore: each native launch (the deck name, chunk,
  restore index, piece, ladder attempt, dump retry, the attempt id) with its outcome (completed, failed, caught abort, early dump). It is
  written at the end of each launch, before any restore. M40's discarded marches are logged with their attempt id.
- **Costs** come from this log. The restore counter continues across refinement restores, so no name repeats. The attempt id links each
  rejected feedback evaluation to its parent attempt.

### 12-6 Clock edges, and N50's horizon (finding 6)

- **Parents:** a parent shorter than `dt_h_min` is allowed (today's rule can produce one at a switch or the end). A parent shorter than
  `drain_pieces` base units cannot run under M49; G3 raises a clear error if one arises, without crossing a switch or the end.
- **Children:** the refinement floor `max(dt_h_min, drain_pieces × the base unit)` applies to children only (§11-2).
- **N50's continuation check** uses the original horizon and switches (§12-2).

### 12-7 The scoring, ordered (finding 8)

- **P2:** (1) any chunk that ran and failed → miss; (2) all three ran and passed → hit; (3) otherwise → unscored.
- **P6b:** if V8 did not proceed → unscored; otherwise (1) any of the four criterion outcomes that contradicts the prediction (the ratio
  failing, S_eq passing, or either chunk-sensitive or numerically unresolved) → miss; (2) all four as predicted → hit; (3) otherwise (a
  criterion not readable, and no contradiction) → unscored.
- The other rows keep §11-7's order: a demonstrated failure is a miss before any "unscored".

## 13. Build readings (2026-12-03, before B)

The build ran on Arik's "Build now" (2026-12-03), tests first:
- **The host** (tests `89d5e75`, code `3be3c59`): the restore copies its snapshot (§11-0); M51 behind `abort_rung` (§11-4, §12-4, §12-5).
- **The coupler** (tests `30af7ee`, code `4e1a429`): M50, the forced queue, the lineage, the checkpoint metadata and the refusals (§11-1,
  §11-2, §12-1, §12-6); the stream reader's committed, partial and discarded attempts (§11-6). On the mock, a refined chunk equals its
  interval prescribed as two sub-chunks on every scientific series (M3), and refine without a flag equals flag bit for bit (M2).
- **The ladder** (tests `2c0d211`, code `f923ac8`, fix `18caeca`): `host_abort_rung` forwarded; the G3 records archived only when on.
  My error: `f923ac8` was committed while W4b-3's T3c failed (the control host always received `abort_rung`); `18caeca` fixed it.
- **The driver** (tests `9ebd736`, `08b02fc`; code `07ac7bc`). The test correction `08b02fc`: the projection writes the header's
  `on_limit` back to G2's "flag" (W4b-3's stream identity compares it), rather than dropping it.
- **Dry checks (read only):** the next-length check on W4b-3-diag's B2 end states gives 0.003122, 0.003472 and 0.003472 d (A1, A2, A3),
  the review's values; the comparator inventory lists 765,272 files.

## 14. Deviations after B

### 14-1 Attempt 1's B failed on N50: three errors in my gate code (2026-12-04; Arik's call "Repair, fresh attempt")

**What happened.** Attempt 1 (`~/parflow-runs/w4b3b/`, B launched 2026-12-03 at `eface96`, on AC) passed its tests (package 59, network
1,673 with 2 expected failures, cases 207) and its manifest. N0 passed for all three arms: under "flag" the changed code reproduces W4b-3's
archive. N50 failed for all three arms, so B failed and stage A did not run.

**The cause: three errors in my N50 comparison, none in the model.**
1. `child_records_equal` subtracted the restore offset from the iterate record's `host.rejected`. That field is the drain policy's
   rejection count, equal on both sides without an offset. §12-2's offset concerns the host **rows'** `rejections`, a different field.
2. The parent's comparison did not exempt `retained`. B0 booked its last iterate (`retained` True); under G3 the parent is discarded
   (False). §12-2 says the parent's disposition is checked apart from its scientific fields.
3. The second child's natives were compared without the first child's map. Its piece-0 deck names the first child's last output as its
   initial pressure (`c0044r12p1a0` against B2's `c0044r4p1a0`). §12-2's bijection applies to every reference.

**Attempt 1's N50, read from its records (reported, not a gate):** in each arm the parent's eight evaluations equal B0's except
`retained`; the structure holds (two depth-1 children, unflagged, one refinement); the first child's records equal B2's except the
record's `host` field under error 1; the first child's natives, the second child's records, both states and the next length (0.003472,
0.003472, 0.003122 d) equal B2's; the second child's decks differ only in the initial-pressure name of error 3. N51: A1's chunk 20 refined
once and the host caught one eligible abort; both children converged.

**The repair (tests first):** the record's `host.rejected` compared without an offset; the parent compared without `retained` (its
disposition checked apart); one name map with an offset per chunk ({first child: 8, second child: 0}) for every reference, the second
child's decks included.

**Attempt 2:** a fresh archive `~/parflow-runs/w4b3b_a2/`, a new B (the suites, the manifest, N0, N50, N51), then stage A. Attempt 1's
records stay as written and are reported.

### 14-2 Attempt 2's stage A crashed at A4: my record code called a missing reader (2026-12-06; Arik's call "Repair, dry-check, fresh")

**What happened.** Attempt 2 (`~/parflow-runs/w4b3b_a2/`, B at `5818b3d`, all on AC) passed B: package 62, network 1,673 with 2 expected
failures, cases 207, the manifest; N0 and N50 (all nine parts) in all three arms; N51 ran (A1's chunk 20: one refinement, one eligible
caught abort at rung 3 with 17 KINSOL failures and last code 3, rung 4 completed, two unflagged children). Stage A ran in order. A0a
(80 chunks) and A0b (79 chunks) reached their ends with no flag and no G3 activity, and their meters passed (I1, I2). A4's model run and
its control completed (189 chunks; control identity True). Then A4's child crashed while it wrote its record, so the parent wrote the
crash record and the order check stopped stage A.

**The cause: my error in the driver.** For a run that is not FOw, `stage_child` called `dg.m40_of`, but `m40_of` is in `w4b3.py`
(W4b-3's §14-1 version), not in `w4b3diag.py`. A0a and A0b are FOw runs and take the other branch, so A4 was the first run to reach
the line. No test exercised that branch. A static audit of `w4b3b.py` (every attribute of an imported module, and every global name a
function reads) finds no other missing name.

**The repair (tests first).** The run's readings move into one function, `run_readings`, which calls `b3.m40_of`. A test runs it on
complete archives: attempt 2's A4 (G3, RC FO) and W4b-3's A2 (G2r, RC); the test skips without them.

**The dry check before B (read only; the scratchpad; nothing written in an archive).** `run_readings` on APFS clones of attempt 2's A4
and W4b-3's A2, A3 and A1 run directories; SA's readers on what the archives allow. B2, E and S need V8 runs and are not dry-checked.

**Attempt 3:** a fresh archive `~/parflow-runs/w4b3b_a3/`, a new B (the suites, the manifest, N0, N50, N51), then stage A from the start.
Attempt 2's records stay as written and are reported.

**Disk (2026-12-06, Arik's call "Delete W4b-3 a1 natives").** Attempt 2's stage A first refused to start: 44 GB free, below the 50 GB
rule (W4b-2d §10-12). I deleted the 200,994 `.pfb` files (14.54 GB) of W4b-3's superseded attempt 1 (`~/parflow-runs/w4b3/`, "reported
only" in its record); none of them is in B's comparator manifest. Every other file is kept. The manifest of the deleted files (path,
size, sha256) is `~/parflow-runs/w4b3/DELETED_pfb_manifest__2026-12-06.json`.

### 14-3 The dry check found two more defects in my driver (2026-12-06, before attempt 3's B; within §14-2's "Repair, dry-check, fresh")

The dry check (§14-2) ran `stage_M` on a clone of attempt 2's A4 (378 of 378 chunks, I1 and I2 True) and `stage_SA` on a scratch output
(attempt 2's A0a, A0b, A4 and their meters; W4b-3's A2, A3, A1 in their places). Both ran to the end. A0b's reading passed. A0a's
reading failed on two parts of W4b-3's repaired identity against G2, and both come from my transcription of W4b-3's driver:
1. **The meter record.** My `stage_M` writes the M2 record's `logs` as `{all_equal}`; W4b-3's `stage_M2` (and W4b-2g's G2 record)
   write `{all_equal, not_equal}`. The identity compares the record, so the meter part fails. A key-by-key comparison of the M2 and link
   records with W4b-3's finds no other difference (W4b-3b's `manifest_check.git_head` is not compared).
2. **The stream header.** W4b-3 gives A0a and A0b G2's caller shape (`prereg`, `arm`, `window` "fo", `contact_override`, `change`); the
   identity removes only `prereg`, `arm` and `change` (W4b-2u's free fields). My `stage_child` writes `prereg`, `run`, `case` and
   `level`, so line 0 of the stream fails.

**The repair (tests first):** the header from one function with W4b-3's rule (`change` names G3; it is free in the comparison); the
M2 record's `logs` as W4b-3 writes it. **The dry check again** on a fresh scratch output: `stage_M` for A0a and A0b with the repaired
code, and A0a's identity on the clone with its line-0 caller replaced by the repaired header (attempt 2's A0a ran with the old header;
only a new run writes the new one). The other runs' readings are not changed by these repairs.
