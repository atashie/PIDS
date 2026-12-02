# W4b-3-diag pre-registration — the flags and the host abort on G2r (archive first)

**Date:** 2026-12-01, registered before any build, reading or run of this package.

**Decision.** Arik, 2026-12-01: "Flag diagnostic". W4b-3 closed with V8 and V4 "not run (screen)" on G2r (record
`validation/sanity/W4b-3_transfer_rungs__2026-12-01.md` §0, §4, §11, §12). This package finds what limits the coupling iteration in the
flagged chunks of W4b-3's screen runs, and what stops A1's host. It reads the archives first. It replays one chunk per arm, and one host
deck, only where the archives cannot answer. It changes no model and adopts no configuration.

**Parents.**
- W4b-3 (prereg `docs/plans/2026-11-23-W4b-3-transfer-rungs-prereg.md`; record above): G2r, the arms A1 (V8 open), A2 (RC loam dry), A3
  (RC clay dry), their archives in `~/parflow-runs/w4b3_a2/`, and the readers repaired in its §14 and its landed-review integration.
- W4b-1d-diag (the per-iterate archive and the checkpoint replay; flagged chunks there were limited on the far side).
- W4b-1d-tol (the host tolerance: ×0.001 aborted at the clay first wetting, row 21).
- W4b-2t (the contact transition at U = 0: the wet-area jump; the "area" override that G2r uses; §8.1: at an active dry wall the U = 0
  closure still switches Ed off).
- W4b-2k, W4b-2x, W4b-2y (host-only deck replays with a deck gate and step-table identity).

**Status:** DRAFT FOR REVIEW when committed (`0cb22ee`). **Amended 2026-12-01** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Built** 2026-12-02 (`a264f05`–`689280b`); stage A frozen (`64dbecc`). **LANDED** 2026-12-02: record `validation/sanity/W4b-3-diag_flags__2026-12-02.md` -- refinement into two sub-chunks resolves every first flag; max_iter 32 resolves A1's and A2's but not A3's (a 2-cycle on the drywell's fill); A1's host abort is tolerance-bound (1e-7 completes; the coupled chunk converges at x0.1, flags at x1); identity exact everywhere; P1 miss, P2 miss, P3 hit, P4 hit, P5 hit, P6 miss. Codex's landed review integrated 2026-12-02 (record §9: "Accept with corrections"). **CLOSED** 2026-12-02 (record §10, Arik's "Refine on flag"). The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
(tests first), B, stage A (archive), stage B (coupled replays), stage C (host deck replays), the readings, the record, Codex's landed
review, Arik's call.

## 0. What I know before this registration

From W4b-3's record and my reading of its archives during W4b-3 (nothing else):
- **The flagged chunks** (`chunk_commit` events, top-level `flagged`), with their start times:
  - A1: 15 (0.0495 d), 16 (0.0526 d), 19 (0.0619 d); then chunk 20 (0.0649 d) ended in a ParFlow abort (`SystemExit: 1`).
  - A2: 44 (0.153 d), 50 (0.174 d), 51 (0.177 d), 52 (0.181 d); stopped "flagged" after chunk 52.
  - A3: 32 (0.111 d), 41 (0.142 d), 44 (0.153 d), 54 (0.187 d), 72 (0.246 d), 90 (0.301 d), 91 (0.304 d), 92 (0.307 d); stopped after 92.
- **G2r's iteration:** max_iter 8, tol_p 2e-4 m, Aitken relaxation (omega0 0.5), `on_limit` "flag": a flagged chunk books its last
  iterate, and no chunk is halved. The residual is the largest of the scaled fill-head and far-pressure differences between two iterates
  (`coupler.py:1268-1270`); converged means ≤ 1, and under M47 the capture residual must also be ≤ 1e-7 m³.
- **A1's chunk 20:** the decks are `c0020p0a0`, `c0020p1a0` (iterate 0, pieces 0 and 1), then `c0020r1p0a0` to `a3` and `c0020r1p0a3d1`
  (iterate 1, piece 0, four ladder attempts and one dump retry). Four of their `.out.txt` files hold "Time step failed" or "Time increment
  is too small" (W4b-3 record §11, finding 6).
- **A3's drywell** reached its V_max (0.0517 m³), and A3 failed M47's carry bound (−3.15e-6 m³ against −1e-7 m³).
- **What I have not read:** any residual trajectory, limiting component, contact state, relaxation weight, native step table or KINSOL
  record of any flagged chunk. The predictions (§6) are written without them.

## 1. Questions

- **Q1 (archive):** in each flagged chunk, which component limits the iteration, how does its residual behave over the eight iterates,
  and does a contact state change while it does?
- **Q2 (replay):** does each arm's first flagged chunk converge when only the iteration budget changes, or only the chunk length?
- **Q3 (host deck):** does A1's host abort go away when only the host tolerance changes?
- **Reported, not decided:** the state at each first flag (the pond, the segments' fill against V_max, the drywell, the host's rung and
  native record), and the converged chunk before each first flag as a control.

## 2. The material

- **Archives, read only:** `~/parflow-runs/w4b3_a2/A1`, `A2`, `A3` (`coupled.npz` where present, `iterates.json` where present,
  `iterates.jsonl`, `checkpoints/`, the native decks and outputs) and their W4b-3 records. A1 has no `coupled.npz` or `iterates.json`: its
  records come from `iterates.jsonl` (the committed chunks and the `partial` records of chunk 20).
- **The flagged population:** the 15 flagged chunks of §0. **The controls:** for each arm, the last converged chunk before its first
  flag (A1 14, A2 43, A3 31).
- **The new archive:** `~/parflow-runs/w4b3diag/` (fresh). Every record is written once.

## 3. Stage A — the archive reading (no model run)

For every chunk in the population and the controls, from the chunk's eight iterate records (or fewer in A1's chunk 20):

**A-1, the trajectory.** Per iterate i: `resid_max` (r_i), `limiting` (the component: `fill:<sid>` or `far:<sid>:<j>`), `limiting_raw_m`,
`omega_in` and `omega_out`; under M47 the capture residual and its `converged` flag.

**A-2, the contact states.** Per iterate, for the limiting component's segment and for every segment: `contact` (head | noflow),
`contact_dry` (seepage | noflow), `wet_frac`, `u_sum` (U), and `network_full` / `full_seg`.

**A-3, the host.** Per iterate: the rung, `rejected`, `tol_used`, the native KINSOL summary (steps, Newton total and maximum, failures).

**A-4, the classification** of each flagged chunk, by these rules in this order (each chunk gets the first that applies, and every feature
is reported):

| class | rule |
|---|---|
| capture-limited | r_7 ≤ 1 on the heads, and the M47 capture residual of the last iterate > 1e-7 m³ |
| host-coupled | any iterate has a rung > 0, a rejected host chunk, or a native failure |
| switching | the limiting segment's `contact`, `contact_dry` or `full_seg` differs between two of the last three iterates, or its `wet_frac` or U crosses 0 between them |
| slowly contracting | q < 0.9, where q is the median of r_{i+1} / r_i over the last four iterates |
| not contracting | q ≥ 0.9 |

For a slowly contracting chunk, the projected budget is n* = 8 + ⌈ln(1 / r_7) / ln q⌉ iterates. The side (fill or far) and the
segment kind (channel, sump, drywell, pad) of the limiting component are reported for every chunk.

**A-5, A1's abort.** From chunk 20's decks, logs and `.out.txt` files: which iterate, piece and ladder attempt each native run was, which
completed, the last printed step and time of each failed run, and the failure line. The run that ended in the `SystemExit` is the one
whose output has no "Problem solved".

**A-6, the controls.** The same features on the last converged chunk before each first flag.

**Stage A's gate (G-A):** every chunk of the population has its iterate records (eight for a committed chunk), their schema fields, and
its checkpoint at the chunk start. A chunk that fails G-A is "not read"; the others are read.

## 4. Stage B — the coupled replays (bounded)

One chunk per arm: the first flagged chunk (A1 15, A2 44, A3 32). Each replay starts from the archived checkpoint at the chunk start
(`run_coupled(start=…, src_dir=<the archive>)`, schedule = [the archived dt]), with G2r's settings, in a fresh directory. The archive is not
written.

- **B0, identity.** G2r unchanged. Gate **I**: every iterate record of the chunk equals the archived one on the R0 fields
  (`w4b2n.R0_FIELDS`) and on the M47 and M49 fields; every native deck and `press.00001` is byte-equal; the end state equals the next
  archived checkpoint. If I fails for an arm, B1 and B2 of that arm are "unread".
- **B1, the iteration budget.** max_iter 32; every other setting as in G2r (tol_p, relaxation, `on_limit` "flag").
- **B2, the chunk length.** `on_limit` "halve" with max_halvings 2 (the coupler's default), max_iter 8; every other setting as in G2r.

**The reading per arm:** "budget" (B1 converges), "length" (B2 converges and B1 does not), "both" (both converge), "neither", or
"unread" (I fails). For B1, the iterate at which r ≤ 1 is reported beside the stage A projection n*.

## 5. Stage C — A1's host deck (host only)

The deck of the first failed native run of chunk 20 (from A-5), run alone in a fresh directory with its archived inputs (W4b-2k's deck
replay).

- **C0, identity.** The archived deck unchanged. Gate **H**: the same failure, at the same printed step, with the same step table up to it.
- **C1, the tolerance.** ResidualTol × 10, × 100 and × 1000 (host_tol_factor 0.01, 0.1, 1); nothing else in the deck changes.

**The reading:** "tolerance-bound" (a looser tolerance completes the run; the first factor that does is reported), "not tolerance-bound"
(no factor completes it), or "unread" (H fails). The coupling's forcing is fixed by the deck, so this reads the host alone.

## 6. Predictions (registered; separate from the readings)

Scored hit, miss or unscored (unscored when a reading it needs is "not read" or "unread").

| | prediction | basis |
|---|---|---|
| P1 | in at least 12 of the 15 flagged chunks, the limiting component is on the far side | W4b-1d-diag |
| P2 | A2's and A3's first flags are "switching" | W4b-2t §8.1 (the U = 0 closure) |
| P3 | no first flag is "capture-limited" | M47 converged in W4b-2g's runs |
| P4 | the identity gate I passes for all three arms | W4b-2t's gate passed; T9's checkpoint regression |
| P5 | A2's and A3's readings are "length" or "both"; neither is "budget" alone | a switch does not settle with more iterations |
| P6 | A1's abort is "tolerance-bound", completing at host_tol_factor 0.01 | W4b-1d-tol row 21 |

## 7. What is built (tests first; mock tests without ParFlow)

- **The stage A readers:** the trajectory, contact, host and abort readers, with the classification rules (A-4) tested on synthetic
  records for each class and for the order of the rules; G-A on a missing record, a missing field and a missing checkpoint.
- **The stage B runner:** a one-chunk replay from a checkpoint with a controls override (B1, B2) that changes only the named keys
  (tested against G2r's call); gate I's clauses, each failing alone on a mutated record or deck.
- **The stage C runner:** the deck replay and its tolerance override (only `Solver.Nonlinear.ResidualTol` changes, tested on the deck);
  gate H's clauses.
- **The binding:** W4b-3's integration rules apply: every reading records the files it opens with their sha256; each stage records the
  digests of the records it reads; a reading fails closed on its exit check; B hashes the source closure and the comparators (the three
  W4b-3 arm directories), and records its manifest.

## 8. Order, costs and conduct

**Order:** B → stage A → stage B (B0, then B1 and B2 per arm) → stage C (C0, then C1) → the readings (written once) → the record →
Codex's landed review → Arik's call.

**Costs:** stage A reads only (minutes). Stage B: nine one-chunk replays at about 20–25 s per eight iterates; B1 up to four times that;
about 15 min in all. Stage C: four deck runs, seconds each. **Allowance:** 2 h of native runs for stages B and C together; a launch's
deadline is the smaller of 30 min and the allowance left.

**Conduct:**
- Every launch is gated on AC in its own command (`pmset -g batt | head -1 | grep -q "AC Power" || exit 1`); long jobs run under
  `caffeinate -s -i`. A battery launch needs a logged deviation and Arik's authorization first.
- Tests before code. No closure edit during B, a replay or a test run. No commit between B and the readings, except this prereg's
  deviations.
- Deviations are logged before the affected reading; a continuation after a failure needs Arik's call.
- The W4b-3 archives are read only; a replay writes only into the new archive.
- A Codex run is awaited by its sentinel file.

## 9. Limits (what this does not establish)

- **A cause beyond the controls tried.** Stage A describes the iteration; B1, B2 and C1 each change one control. A reading of "neither"
  or "not tolerance-bound" leaves the cause open.
- **Other chunks.** Stages B and C replay one chunk per arm. The later flags are read from the archive only.
- **A fix.** A "budget", "length" or "tolerance-bound" reading names a candidate for a later registration. It does not show that the
  candidate passes W4b-3's screen or keeps A0's identity with G2.
- **The host deck replay** fixes the coupling's forcing; a coupled run at a looser tolerance can differ.
- **L1 only, and these constructions, initial states and forcing only.**

## 10. Deviations

None.

## 11. Amendments before the build (Codex's prereg review, 2026-12-01)

The review: `validation/sanity/W4b-3-diag_prereg_critical_review__2026-12-01.md` (untracked; sha256 bad3f86a...; "Amend before building").
Where this section and the text above differ, this section governs. Sections 0–10 stay as registered.

### 11-0 What the review exposed (disclosed before any amended rule)

To check feasibility, the review computed some of stage A's readings from the archives. I have now read them in the review, and so they
are known before this amendment:
- the last iterate's limiting component is on the far side in **10 of 15** flagged chunks, and some iterate is far-limited in 15 of 15;
- under §3's switching rule, neither A2's nor A3's first flag is "switching"; A3's first flag (chunk 32) ends on `fill:20` (the drywell),
  whose head-contact slice count changes 5 → 4 → 4 over the last three iterates (in `wl.slices[20].head`);
- no first flag is "capture-limited"; A3's chunks 90–92 end with head residuals 0.265, 0.131 and 0.027 but capture residuals 3.1e-6,
  2.0e-6 and 1.3e-6 m³ (not converged under M47);
- A2's chunk 44 has q = 0.762 although its last residual rises from 6.05 to 21.37; A2's chunk 50 has the tail ≈ [12.7, 124.2, 120.5,
  12.0];
- A1's converged control (chunk 14) has native failures [4, 5, 3, 1] in its last piece, so recovered host failures occur without a flag;
- **the archive already holds C1's ×10 arm:** `c0020r1p0a2` differs from `c0020r1p0a0` only in ResidualTol (1e-8 against 1e-9), and it
  failed (last table row at 0.000672 d). The terminal abort is `c0020r1p0a3d1` (InitialStep 7e-6, MaxConvergenceFailures 9), with no
  step table and no failure line in its `.out.txt`; its last KINSOL attempt is at 0.001035 d with return code 3.

The predictions of §6 stay as registered. §11-10 freezes how they are scored, before stage A runs.

### 11-1 The populations (finding 5)

Three populations, gated apart:
- **the 15 committed flags**, eight iterate records each;
- **the 3 converged controls** (A1 14, A2 43, A3 31), with 4, 6 and 4 iterate records;
- **one censored chunk**, A1's chunk 20: one completed evaluation (iterate 0, from the stream's uncommitted records) and a failed host
  run in iterate 1. The failed iterate's residual and contact state are not archived: they are "unavailable", not zero.

The stream's `update` and `accept` events are applied before the records are read. Where `iterates.json` exists, it must equal the
stream's records (it does in A2 and A3). Attempt 1's A2 archive is byte-identical in its iterates; it is not pooled and not read.

### 11-2 Stage A's features, and one class only (findings 6, 7, 8)

The class table of A-4 is replaced. Each flagged chunk gets **features**, all reported:
- **M47 status of the booked iterate:** the head residual r_7 and the capture residual. "Capture-limited" = r_7 ≤ 1 and capture > 1e-7 m³
  (the only class kept).
- **The limiting component:** the booked (last) iterate's `limiting` (fill or far, segment, layer, segment kind); beside it, the iterates
  at which a far component limits.
- **The switching inventory** (the input or trial state of the last three iterates), each item reported apart: the lumped `contact` and
  `contact_dry` (absent fields allowed where the construction has none, such as a drywell); `wet_frac` or U crossing 0; the drywell's
  head and seepage slice masks (`wl.slices`); the water-limited branch. It is reported for the last iterate's limiting segment and, as
  counts, for every segment. `full_seg` and `network_full` are the network's output state and are reported apart from the contact.
- **The trajectory:** r_0 … r_7; q = the median of r_5 / r_4, r_6 / r_5 and r_7 / r_6 (a registered convention: the last four residuals);
  the number of increases among those three ratios; the four-ratio median beside it. n* = 8 + ⌈ln(1 / r_7) / ln q⌉ is a conditional
  geometric extrapolation, reported only when q < 1 and r_7 > 1. The residual is the map's output minus its input in one evaluation,
  before relaxation (`coupler.py:1266`).
- **The host census,** per iterate, over both pieces, every ladder attempt and every dump retry (from the decks, logs and `.out.txt`,
  not only the record's last-piece `native`): recovered nonlinear failures, failed native runs, policy rejections, terminal aborts.
  "Host difficulty observed" is an attribute, not a class.

The deck names are `c<k>[r<n>]p<i>a<a>[d<m>]`: `r` counts the host's restores (it equals the feedback iterate in these streams), `p` is
the piece, `a` the ladder attempt, `d` the dump retry.

### 11-3 Stage B: success under M47, and refinement in place of halving (findings 1, 9)

- **Success** of a coupled chunk = a committed endpoint whose booked iterate has r ≤ 1 and an M47 capture residual ≤ 1e-7 m³. The carry
  debt is reported beside it.
- **B2 is replaced** (M47 refuses `on_limit` "halve", `coupler.py:466`; `schedule=` refuses halving, `coupler.py:2154`). **B2, refinement
  under G2r's rules:** the chunk's interval is prescribed as two sub-chunks that tile it on the host clock (base-unit halves, unequal
  when the chunk has an odd number of base units, as A1's 0.003123 d does), with `on_limit` "flag" and max_iter 8. The M41′ caps and the
  M49 pieces follow each sub-chunk. Success = both sub-chunks succeed and the endpoint is reached. **B2b**, run only when B2 does not
  succeed: four sub-chunks, the same rules. This tests refinement under G2r's rules, not the chunk length alone.
- **B3, combined** (run only when B1, B2 and B2b do not succeed): max_iter 32 with the two-sub-chunk refinement.
- **B4, the coupled host tolerance (A1 only):** A1's chunk 20 replayed from `c0021.npz`. **B0′** (G2r unchanged) must reproduce the
  same terminal abort in the same deck after the same decks. Then host_tol_factor 0.1 and 1 (ResidualTol 1e-7, 1e-6), nothing else
  changed. Success = the chunk commits and reaches its end; whether it is flagged is reported.
- **The outcomes per arm's first flag** (disjoint): "budget only" (B1 succeeds; B2 and B2b do not), "refinement only" (B2 or B2b
  succeeds; B1 does not), "either" (B1 succeeds, and B2 or B2b succeeds), "combined only" (only B3 succeeds), "neither" (every completed
  test fails), "unread" (I fails), "censored" (a needed replay ended by a deadline or the allowance).
- **Failures inside a replay:** a model failure (W4b-3's `classify_failure` = "infeasible") is a reading of that test ("aborted"). Any
  other exception is a crash: the stage stops for Arik's call. C0 and B0′ reproduce a failure on purpose; that is their reading.

### 11-4 Gate I, the comparison contract (finding 2)

The start checkpoints: A1 `c0016.npz`, A2 `c0045.npz`, A3 `c0033.npz` (and `c0021.npz` for B0′). Gate I passes when all of these hold:
- **Iterate records:** every record of the chunk, mapped from the replay's local index 0 to the archived index k, equal on every field the
  archived record holds (the A features included: residuals, limiting, V_mid, Psi, omega, E/Ew/Ed/F and their proposals, accepted, gap,
  correction, wet_frac, s_sum, u_sum, contact, contact_dry, network_full, full_seg, `wl`, `m34`, `m47`, `m49`, capture_diag, the host
  block). A field present on one side only fails. Only `k` and run names are mapped.
- **Natives:** the complete inventory (16 decks and 16 `press.00001` for an eight-iterate chunk at rung 0, plus every ladder attempt and
  dump retry the archive holds for the chunk), each deck equal key by key after the run-name mapping, each press byte-equal, each step
  table equal.
- **The end state:** the replay's end equals the next archived checkpoint on the scientific state (press, satur, pond, the network
  volumes, the M47 carry, the sub-model states, the M49 tags, the drywell, `dt0`). The host's row counters (`n_rows`, `n_piece_rows`,
  `n_attempts`) and `vconv` are exempt: `restore_from` does not restore `vconv`, which only K2's contact uses, not G2r's lumped contact.
- **The inputs:** the checkpoint's sha256 and the staged copies' digests recorded.

### 11-5 Stage C, renamed targets and staging (findings 3, 4)

- **The targets, named and digested:** `c0020r1p0a0` (the first failed native solve, ResidualTol 1e-9), `c0020r1p0a2` (the archive's own
  ×10 arm, failed) and `c0020r1p0a3d1` (the terminal abort).
- **Staging:** the original database and copies of its eight inputs and their `.dist` files, in a fresh directory. W4b-2k's `replay_db`
  is not used: it changes `TimingInfo.DumpInterval`, `Solver.PrintQxOverland` and `Solver.PrintQyOverland`.
- **C0, identity:** each of the three decks unchanged reproduces its archived result: a0 and a2 the same failure at the same step table;
  a3d1 the abort with no step table.
- **C1:** a0 with ResidualTol × 100 and × 1000 (1e-7, 1e-6); only that key changes. The ×10 arm is the archive's a2 (replicated by C0).
- **Per run, three answers kept apart:** the native solve reaches its stop time ("Problem solved" is not enough: a0, a1 and a2 print it);
  the run leaves a host-usable endpoint dump (`dump_at` at the endpoint, as `phase_complete` needs); the step sequence (a looser tolerance
  can change it). "Rescues the first failed native solve" is a deck reading. "Prevents the terminal abort" and "completes the coupled
  chunk" are read only from B4.

### 11-6 Binding and protection (finding 11)

- **Bound inputs:** the parent records (`W4b3_A1`, `W4b3_A2`, `W4b3_A3`, their launch records), the selected checkpoints, the complete
  streams, the deck inventories of every replayed chunk, every staged input and `.dist`, every output used in a reading, and the
  executable, its libraries and the configuration (W4b-3's manifest rules). Digests are verified when an input is consumed; a missing input
  refuses (no silent omission), and an inventory that gains or loses a file refuses.
- **Protection:** a replay runs only on copies in the new archive; no link into the source archive; the resolved destination paths must
  differ from every source path. The source inventories' digests are verified again after each stage. Records are created exclusively
  (`open(..., "x")`), with a test that a second write fails.
- The tracer records Python file opens only; the native runs' inputs are bound by the staged copies' digests.

### 11-7 The order, the costs, the stopping (finding 12)

- **Order:** B → stage A (its record written once and committed: the census, the features, the archived tolerance evidence, the
  questions left) → stage B, per arm in the order A2, A3, A1: B0, B1, B2, then B2b and B3 when eligible; then A1's B0′ and B4 → stage C:
  C0 (three decks), C1 (both factors, whatever C0 shows) → the readings → the record → Codex's landed review → Arik's call.
- **Costs:** the parent runs cost about 47 s (A2) and 32 s (A3) per eight evaluations. B0 and B1 on three arms: about 10 min; B2, B2b
  and B3: about 15 min; B0′ and B4: about 5 min; C: under 2 min. **Allowance:** 2 h for stages B and C; each launch's deadline is the
  smaller of 30 min and the allowance left, enforced on the process group (W4b-2d's launch). Failed launches and retries count.

### 11-8 Predictions: the frozen scoring (finding 10)

- **P1:** the booked (last) iterate's `limiting`; denominator 15; "far" = a `far:` component. The any-iterate count is reported beside
  it. (By §11-0 this scores a miss.)
- **P2:** §3's switching rule as written (the lumped contact, `contact_dry`, `full_seg`, `wet_frac` or U crossing 0, for the last
  iterate's limiting segment over the last three iterates). The drywell slice inventory is reported apart and does not score P2. (By §11-0
  this scores a miss.)
- **P3:** as written, on the booked iterate. (By §11-0 this scores a hit.)
- **P4:** a gate I that runs and fails is a miss; unscored only when a replay cannot run.
- **P5:** "length" reads as "refinement only", "both" as "either". The registered basis ("a switch does not settle with more iterations")
  conflicts with W4b-2t's C64, which converged at iterate 10; it stays as written.
- **P6:** as written: "completing at host_tol_factor 0.01" is scored on C0's replication of a2 (the ×10 deck). By §11-0 the archive
  already shows a2 failing.
- No new prediction is added.
