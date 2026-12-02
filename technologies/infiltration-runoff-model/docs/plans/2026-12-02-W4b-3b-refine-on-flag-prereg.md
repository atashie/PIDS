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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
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
