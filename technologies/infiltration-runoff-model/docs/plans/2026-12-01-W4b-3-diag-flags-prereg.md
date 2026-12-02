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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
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
