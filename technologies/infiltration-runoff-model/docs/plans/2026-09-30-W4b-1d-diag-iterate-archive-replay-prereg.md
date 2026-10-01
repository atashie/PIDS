# W4b-1d-diag pre-registration — the per-iterate archive, a reproducible chunk-start state, and the replay of the clay pad's flagged windows

**Date:** 2026-09-30 (registered before any build or run). **Parent:** the represented-network plan
(`2026-09-23-represented-network-plan.md`); W4b-1d (`2026-09-29-W4b-1d-feedback-acceptance-wall-stability-prereg.md`,
record `validation/sanity/W4b-1d_feedback_acceptance_wall_stability__2026-09-29.md` §8–§9) and its Codex review
(`validation/sanity/W4b-1d_critical_review__2026-09-30.md`, findings 4 and 6, pathway §8 item 1), whose adopted
pathway (record §9.3 item 1) makes this package the prerequisite of any change to the interface loop. **Status:**
FINAL when committed; deviations go in §7 before the affected gate is evaluated.

**Approved by Arik 2026-09-30:** "proceed with the next step" on the reply that proposed this package as the next
step of the review's pathway.

**Label.** W4b-1d-diag ("the W4b-1d diagnostic"). It changes nothing in the registered algorithm of W4b-1d; the
run-set results of W4b-1d (R-A, R-B, R-C/R-D, R-E FAIL, R-F, C1″ FAIL) are NOT re-read here. W4b-1e (capture timing),
W4b-1f (the host geometry and the receiving boundary) and W4b-1g (the wall's vertical input) keep their labels and
follow.

## 0. What this package is

A bounded diagnostic, no physics change, no solver change, no new ladder: (a) the interface loop archives EVERY
iterate of EVERY attempt of every chunk, discarded attempts included; (b) the coupled experiment can be restarted
from a chunk-start state that is sufficient (host, network, radial sub-models, pending volumes, the adaptive
history, the carried native step) and this is TESTED by replaying; (c) the clay pad's two flagged windows (the dry
clay's first wetting and the rain-off) are replayed with the algorithm unchanged and read: which component of the
190-component interface residual limits, whether contact / capacity / drain-cap switches coincide with the
residual's rises, where the Aitken weight sits; (d) the halving confound the review found is separated by a
constant-forcing variant on the four flagged chunks; (e) the pressure residual is related to the flux / volume
error by a tighter-tolerance replay of the same windows on the same schedule, so that the flagged chunks' effect on
the run's books is BOUNDED in litres. What comes out is the evidence for choosing (or declining) a narrowly targeted
change to the loop, registered afterwards; nothing here selects that change.

Facts from the archives and the code this registration rests on, read at registration time (NOT predictions):

- **The clay run** (`~/parflow-runs/w4b1d/V2_L1/coupled.npz`, the W4b-1d R-E run: V2 L1, `FEEDBACK_1D` =
  `dict(max_iter=8, tol_p=2e-4, relax="aitken", omega0=0.5, on_limit="halve", max_halvings=2, host=True)`): 270
  chunks, 483 retained iterates, 373 host restores tagged `feedback`, 20 halvings, 4 flagged chunks; the interface
  evaluations 270 + 373 = 643 (= 483 + 8 per discarded attempt: every non-final iterate of an attempt restores the host
  once, a discarded attempt at the limit restores once more); coupled wall 206.5 s; the run directory 677 MB, 34,064
  files (every attempt's ParFlow files kept under `c<k>[r<n>]a<a>[d<m>]`).
- **The flagged chunks** (chunk index k = the row of the archived series; t_start → t_end; the retained attempt after
  two halvings; `feedback_log` holds the retained attempt's residual history only):
  k = 19, 0.057911 → 0.058713 d (dt 8.02e-4; the first attempt 3.208e-3), residuals 110.5, 56.1, 3.25, 4.59, 1.89, 3.64,
  1.58, **1.061**, ω 0.168; k = 21, 0.059504 → 0.060290 (7.86e-4), 401.4, 180.4, 88.8, 15.3, 87.9, 12.7, 11.2, **88.216**,
  ω 0.963; k = 22, 0.060290 → 0.061074 (7.84e-4), 813.9, 298.7, 94.5, 115.5, 176.3, 68.8, 108.3, **62.029**, ω 0.102;
  k = 254, 0.602365 → 0.605885 (3.52e-3), 111.9, 17.9, 19.0, 15.1, 11.0, 3.90, 3.31, **14.916**, ω 0.371. Around them the
  loop converged: k = 17 (5 iterates, residual 0.68), 18 (5, 0.35, one halving, final ω at the clamp floor 0.050), 20
  (7, 0.55, two halvings), 23 (7, 0.28, one halving; the wall's wet fraction drops to 0 here), 24 (6, 0.08, two
  halvings), 25 (5, 0.45, one halving); 252 (7, 0.16 — the storm's last chunk, 5.5e-4 d), 253 (6, 0.90), 255 (8, 0.75, two
  halvings).
- **The windows registered for replay.** A = chunks 17–25 (t 0.053008 → 0.064915 d; 9 chunks, Σdt 0.011907 d; 59
  retained iterates, 154 host restores → 163 evaluations; 13 halvings; wet exchange 6.739 L, inflow 59.259 L, spill 0).
  B = chunks 252–255 (t 0.599450 → 0.611093 d; 4 chunks, Σdt 0.011643 d; 29 iterates, 57 restores → 61 evaluations; 4
  halvings; wet exchange −0.120 L, inflow 9.142 L, spill 11.124 L).
- **The interface state** (`coupler.py`, `run()`, the `feedback` branch): x = (V_mid per segment [19], Ψ = the far
  band-layer pressures per segment [19 × 9 band layers, layers 6–14 of 16 at dx = 0.25 m]) — 190 components; the
  residual r = (h(V_mid,out) − h(V_mid), Ψ_out − Ψ) / tol_p, accepted when max|r| ≤ 1; Aitken's ω from the 190-vector
  secant, clamped to [0.05, 1.5]; at the limit the chunk is halved (quantized) at most twice from the chunk-start
  states (`states0`, the host's `snapshot()`), then accepted flagged. Inside the halving loop `inflow =
  removed_prev / dt` is recomputed with the halved dt — the previous chunk's whole pending volume enters the shortened
  chunk at twice the rate per halving (the review's finding 4: chunk 19's 11.938 L over 8.02e-4 d = 14.89 m³/d against
  3.72 m³/d on its first attempt). The retained iterate's E is what the network used, the host received and the ledger
  books.
- **What a chunk-start state consists of** (read from the code): the coupler's t, V (19), `removed_prev` (the pending
  volumes per segment), `q_hat` / `q_prev` (the adaptive chunk rule's inflow history per sump cell), `overflow_rate` /
  `exch_rate` (19 each); every wet and dry radial sub-model's `state()` (ψ over 96 nodes, its clock, I_wall, I_far, its
  own adaptive step `dt`, counters); the host's `snapshot()` (the initial-condition reference `ic` = the chunk-start
  pressure PFB's name, t, k, the carried native step `dt0` = min(ParFlow's last step, dt), `press`, `satur`, `pond`,
  `removed`, `inflow`, the cumulative meters, the row / attempt / near-miss counts). A pressure PFB alone is not a
  restart of the coupled experiment (the review's finding 4); nothing in the loop carries a halving across chunks
  (dt is recomputed by `chunk_length` at every chunk start).
- **Determinism evidence:** W4b-1d's R-D re-run (prereg §7 deviation 8) reproduced chunks 0–191 of the crashed run and
  the registered near miss at chunk 192; the archives' `attempts` list every chunk as `carried step`.
- **The conductance scale for the bound of §3 T1:** on the clay pad the segments' chunk conductance g = E/(head − far)
  read 0.263 m²/d (W4b-1d deviation 5); a head residual of r × 0.2 mm therefore corresponds to an exchange-rate error
  of order g·r·2e-4 m: for r = 88 on a 7.9e-4 d chunk ≈ 4.6e-3 m³/d × 7.9e-4 d = 3.6e-6 m³ = 3.6 mL. This is the linear
  estimate T1 tests; it is not assumed.

## 1. Questions

1. **Is the archive complete and consistent** (A1)? Every iterate of every attempt, with the retained attempt's
   count, final residual and history equal to the W4b-1d archive's `fb_iters`, `fb_resid`, `feedback_log`.
2. **Does the re-run reproduce the archived clay run** (R0)? The prerequisite for reading the replays as readings of
   the registered run.
3. **Is the chunk-start state sufficient** (R1)? A replay from a checkpoint, in a fresh directory and process,
   reproduces the run's series over the window — the review's "reproducible chunk-start state".
4. **What limits the loop on the flagged chunks** (X2, readings with registered predictions, no pass / fail)? The
   limiting component per iterate, the switch coincidences, the Aitken weight's position, the classification of every
   attempt's history.
5. **Does the halving confound matter** (F1, a registered prediction, no pass / fail)? The same chunk halved under a
   held forcing rate against the registered rule.
6. **How large is the flagged chunks' effect on the books** (T1, a gate)? The registered run's window books against a
   tighter-tolerance replay on the same schedule: a bound in litres, or the statement that no bound is established.

## 2. Construction

### 2.1 M17 — the per-iterate archive (`Coupler(feedback=..., archive_iterates=True)`)

For every chunk k, every attempt a (= the halvings taken before it: 0, 1, 2) and every iterate i of that attempt, one
record: k, a, i, t, dt, the inflow per segment [m³/d] and the pending volume it delivers [m³]; x_in (V_mid [19], Ψ
[19 × 9]) and x_out; the raw residual per component in metres and the scaled residual; the limiting component's name
(`fill:<sid>` or `far:<sid>:k<layer>`), its raw value; the Aitken ω that produced this iterate's x_in (ω₀ for i = 0)
and the ω computed after it (none on the attempt's last iterate); the sub-models' proposal E, Ew, Ed, F per segment and
the accepted exchange after the availability correction, the gap; the wet fractions, s_sum / u_sum per segment and the
contact kind per segment (head / noflow, seepage / noflow on the dry part); `network_full`; the host step's drain
request, scale index and rejected count (the drain ladder), the return total, the spill total; the capture per
segment read from THIS iterate's host state (the read-back's arithmetic without its raise, labelled diagnostic); the
host run's name for this iterate (`c<k>[r<n>]a<a>[d<m>]`, stored on the host's row); whether the iterate was the one
retained. Archived by the driver as `iterates.json` beside `coupled.npz`. The booked quantities of the run are
untouched: the archive is a reading of what the loop already computes.

### 2.2 M18 — the chunk-start checkpoint and the replay (`Coupler.checkpoint()`, `run(start=, on_chunk_start=)`)

`checkpoint()` returns the chunk-start state of §0 (the coupler's scalars and arrays, every sub-model's `state()`,
the host's `snapshot()` incl. `ic`, `dt0`, `k`); the driver saves one per chunk as `checkpoints/c<k>.npz` (the
pressure PFB it references stays in the run directory). `run(start=ck)` initializes the loop from a checkpoint
(t, V, pending, the adaptive history, the sub-models restored, the host restored — on a FRESH `ParFlowHost` via
`restore_from(ck, src_dir)`, which copies the referenced PFB into the new working directory and sets the state; the
host's chunk counter continues, so the replay's run names repeat the original's in the new directory). The series
returned start at the checkpoint (the first row is the checkpoint's state); the ledger is the window's own (the
cumulative counters start at zero). Two diagnostic options on the same entry point, both OFF in the registered
algorithm and used only where §2.3 says: `schedule=[dt_1, …]` forces the chunk lengths (must tile [t_start, t_end]
on the host clock, else `ValueError`; with it `on_limit` must not be `halve`), and `feedback["halving"] =
"hold_rate"` (the registered rule is `"registered"`): under `hold_rate` a halved attempt delivers the pending volume
at the FIRST attempt's rate, `inflow = removed_prev / dt_0`, and the undelivered remainder stays pending for the next
chunk — a changed rule, labelled wherever it is reported, never applied to a gate of W4b-1d.

### 2.3 The run set (`parflow/cases/w4b1dd_diag.py --gates X0,X1,X2,X3,X4,W4b1dd_summary`, `~/parflow-runs/w4b1dd/`)

| Run | What | Purpose |
|---|---|---|
| X0 `V2_L1` | the clay pad at L1, coupled only (no control), the W4b-1c construction and `FEEDBACK_1D` exactly as W4b-1d's R-E, with M17 on and a checkpoint at every chunk start | A1, R0; the source of X2 and of every checkpoint |
| X1 `A_replay`, `B_replay` | from `c17` to 0.064915 d and from `c252` to 0.611093 d, fresh directories, a fresh process, the algorithm unchanged | R1 |
| X2 | readings of X0's `iterates.json` over chunks 17–25 and 252–255 | the limiting component, the switches, ω, the classification |
| X3 `F19`, `F21`, `F22`, `F254` | from `c19`, `c21`, `c22`, `c254` to t_start + dt_0 (dt_0 = the chunk's first-attempt length, read from X0's archive), `halving="hold_rate"`, otherwise the registered algorithm | F1 |
| X4 `A_tight`, `B_tight` | the two windows from `c17` / `c252` with `schedule` = X0's accepted chunk lengths over the window, `tol_p = 2e-5`, `max_iter = 32`, `on_limit = "flag"` (no halving: the schedule is fixed), Aitken as registered | T1 |

Cost estimate: an interface evaluation ≈ 0.32 s (X0's 643 in 206 s); X0 ≈ 4 min (+ the archive's overhead); X1 ≈ 224
evaluations ≈ 1.5 min; X3 ≈ 4 × ≤ 24 ≈ 1 min; X4 ≤ 13 × 32 ≈ 2.5 min; total ≈ 10 min wall, sequential.

### 2.4 The readings (X2) — definitions fixed here

Per iterate: the limiting component (argmax of |r_scaled|), its raw residual [mm]; the switch indicators per segment
between consecutive iterates of an attempt: the wet fraction changed (> 1e-9), the contact kind changed, `network_full`
changed, the drain cap binding changed (cap < request on any of the segment's sump cells), the host's ladder scale
index changed; ω at the clamp floor (0.05) or ceiling (1.5). Per attempt, from its residual history r_0 … r_{n−1}, the
class by precedence: **converging** — r_{n−1} is the history's minimum and ≤ 0.5·r_0; **chattering** — the successive
differences change sign ≥ 3 times; **stalled** — the last three residuals lie within a factor 2 of each other and > 1;
otherwise **irregular**. (Applied to the four archived retained histories of §0 this rule reads k = 19 converging,
k = 21, 22, 254 chattering — stated here so the rule is seen to be fixed before the discarded attempts are read.)
Per flagged chunk: the coincidence count = the number of iterate transitions at which the residual rises AND a switch
indicator changes on the limiting component's segment.

## 3. Gates (criteria fixed here; every number reported)

| Gate | Statement | Criterion / registered prediction |
|---|---|---|
| **A1** (the archive) | X0's `iterates.json` | PASS ⇔ the number of records = Σ_k (1 + `fb_host_restores`[k]) = chunks + host restores; for every chunk the retained attempt's record count = `fb_iters`[k], its last scaled residual = `fb_resid`[k] to 1e-12, and for the flagged chunks its history = `feedback_log`'s to 1e-12; every discarded attempt has exactly `max_iter` = 8 records. Prediction: 643 records, PASS |
| **R0** (the re-run) | X0 against the W4b-1d archive `V2_L1/coupled.npz` | PASS ⇔ `times` equal exactly, and `V_seg`, `exchange_wet`, `network_inflow`, `fb_resid` agree to 1e-10 relative (floor 1e-12 absolute) at every row, `fb_iters`, `fb_halvings`, `fb_host_restores`, `fb_flag` equal. Prediction: PASS (deterministic) |
| **R1** (the chunk-start state) | X1's two replays against X0 over their windows | PASS ⇔ the same clauses as R0 on the window's rows AND every iterate's scaled residual of every attempt equals X0's archive to 1e-10, AND the replays' host run names repeat X0's. Prediction: PASS |
| **X2 predictions** (no pass / fail) | the readings of §2.4 | (P-a) on k = 21 and 22 the limiting component of the retained attempt's last iterate is a far band-layer pressure, not a fill head; (P-b) on ≥ 2 of the 4 flagged chunks a switch indicator changes on the limiting segment within the retained attempt; (P-c) ω sits at the clamp floor on ≥ 20 % of window A's relaxing iterates. Each read as held / not held |
| **F1** (the halving confound; no pass / fail) | X3 against X0 over each span | the prediction: on ≥ 2 of the 4 chunks the `hold_rate` span ends with fewer flagged chunks, or with a lower final scaled residual on its first flagged chunk, than the registered rule's span. Reported per chunk: every attempt's history under both rules, the flags in the span, the exchange / capture / spill volumes over the span (labelled `hold_rate`) |
| **T1** (the bound) | X4 against X0 over each window | PASS ⇔ over each window \|Σ(E_reg − E_tight)·dt\| ≤ 0.1 L, \|Δ capture\| ≤ 0.1 L, \|Δ spill\| ≤ 0.1 L, \|Δ runoff\| ≤ 0.1 L (the window's own books, 10 % of C1″'s runoff tolerance: the flagged chunks then cannot turn a C1″ reading) AND every X4 chunk converged (residual ≤ 1 at 2e-5 within 32). If an X4 chunk does not converge, its reference is that chunk's minimum-residual iterate and T1 reads **FAIL-INCOMPLETE**: the bound is not established (reported as such, never as PASS). Reported per chunk and segment: ρ = \|ΔE·dt\| / (g·r_reg·tol_p·dt) with g from X0 (where the wall is wet), the linear factor. Prediction: PASS, the differences of order 10–20 mL |

## 4. What is built (TDD; the mock tests without ParFlow, in `network/tests/test_w4b1dd_diag.py`)

M17 + M18 in `coupler.py`; `ParFlowHost.restore_from` and the run name on the host's row in `parflow_host.py`; the
driver `parflow/cases/w4b1dd_diag.py` (X0–X4, the readings of §2.4, the evaluator `evaluate_w4b1dd` → `W4b1dd_gates.json`,
`W4b1dd.json`); the tests: (i) on the responding mock host (the M-mock chain of W4b-1d) the archive's record count
equals chunks + host restores and the retained records reproduce `fb_iters` / `fb_resid` / `fb_log`; (ii) a checkpoint at
chunk 5 of a 20-chunk mock run replays chunks 5–20 to 1e-12 on every series (the mock's snapshot round-trips through
`restore_from`); (iii) `hold_rate` delivers `removed_prev / dt_0 × dt` on a halved attempt and carries the remainder,
the ledger closing to 1e-9 of the volume moved; (iv) `schedule` forces the chunk lengths and rejects a non-tiling
schedule and `on_limit = "halve"`; (v) the classification rule of §2.4 on the four archived histories (k = 19
converging; 21, 22, 254 chattering) and on synthetic stalled / irregular ones; (vi) the evaluator's clauses on synthetic
summaries (A1, R0, R1, T1 incl. FAIL-INCOMPLETE).

## 5. Order, cost, stop rules (correctness stops only; no count or wall-time clause is a stop)

1. This file committed. 2. The build with its tests; **stop** if any test of §4 fails after the build (no ParFlow).
3. X0; A1 and R0 read. **Stop** if R0 FAILS: the environment does not reproduce the registered run, so no replay can
be read as a reading of it — report, no X1–X4. 4. X1; R1 read. If R1 FAILS: the differing quantity is reported, the
omission in the checkpoint logged as a deviation and fixed (a construction failure of the diagnostic tool, no change
to the registered algorithm), X1 re-run ONCE; a second FAIL **stops** X3 and X4 (X2 is still read from X0's archive,
which does not depend on the replay). 5. X2, X3, X4; F1 and T1 read. 6. Record
`validation/sanity/W4b-1d-diag_iterate_archive_replay__2026-09-30.md`, plan §12 row, memory, commit; stop for review.
Budget: build ≈ 4 h, runs ≈ 10 min wall.

## 6. Out of scope, stated

Any change to the registered algorithm of W4b-1d's run set (tol_p, the clamp, max_iter, the halving rule, an Aitken
guard) — `hold_rate` and the tight tolerance are window diagnostics under their own labels; a re-reading of R-E (its
FAIL stands) or of any W4b-1d gate; the loam pad and V3; the controls; W4b-1e's questions (capture timing); the
selection of a solver modification (registered separately after this record, if the readings support one); any
validation claim; any retuning.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

1. **2026-09-30, §2.4's illustration (found by applying the registered rule to the four archived histories while
   writing its test, before any build or run):** the parenthetical "this rule reads k = 19 converging, k = 21, 22, 254
   chattering" miscomputed k = 22. Its history 813.9, 298.7, 94.5, 115.5, 176.3, 68.8, 108.3, **62.029** ends at its
   minimum (62.029 < 68.759) and ≤ 0.5 × 813.9, so the rule as written reads **k = 22 converging** (with 4 sign changes
   along the way). The RULE stands as registered (converging first by precedence; changing it now to fit the
   illustration would be tuning); the test pins the rule's actual reading of the four histories: 19 converging (4 sign
   changes: − − + − + − −), 21 chattering (3), 22 converging (4), 254 chattering (3). Noted as a limitation of the rule to carry into
   the record: "converging" reads the endpoint against the start, not the path — the sign-change count is reported
   beside the class for every attempt.
2. **2026-09-30, §2.3 X3's span end (found while building the driver, before X3 is run):** "to t_start + dt_0" is not
   in general a chunk boundary of X0 (the halved chunks are followed by chunks of their own adaptive lengths: for k = 19,
   t_start + dt_0 = 0.061119 d falls inside X0's chunk 23, 0.061074 → 0.062630). So that both runs cover the same span,
   X3 runs to **the first X0 chunk boundary at or after t_start + dt_0** and F1 compares X0's rows from the flagged row
   to that boundary against the `hold_rate` run over the same interval; the target time and the boundary chosen are
   reported per chunk. No gate is touched (F1 has no pass / fail).
3. **2026-09-30, §0's cost fact and §2.3's estimate (found on reading X0's timing, logged before any replay is
   read; no gate):** the "coupled wall 206.5 s" cited from the archive is the HOST's ParFlow wall (`W4b1d_V2.json` was
   rebuilt from the archives by `W4b1d_summary`, whose `wall_s` is the host ledger's), not the coupled run's. X0's
   coupled wall is **455.9 s**: host 195.3 s, sub-models 251.6 s, network 3.5 s, correction 4.6 s over 643
   evaluations — ≈ 0.71 s per interface evaluation, not 0.32. The run set's cost is ≈ 2.2 × the estimate (still
   minutes); the budget is an expectation, not a gate (§5).
4. **2026-09-30, §2.4's wet-fraction switch indicator (found on reading X0's iterates, logged before X2 is read into
   the record; no gate):** the indicator "the wet fraction changed (> 1e-9)" is CONTINUOUS — on a partly wet wall the
   wet fraction moves with V_mid at every relaxed iterate (window A: ≤ 0.012 per transition on the first two
   transitions of an attempt, then ≤ 1e-4) — so it fires on nearly every transition and does not mark a switch. The
   four DISCRETE indicators (contact kind, `network_full`, the cap binding, the ladder's scale index) change on NO
   transition of any attempt of the four flagged rows. P-b is reported both ways: as registered (held, 3 of 4, by the
   wet-fraction indicator alone) and on the discrete indicators (0 of 4); the coincidence counts likewise. The
   indicator set stands as registered; the record states which reading carries meaning.
5. **2026-09-30, R1 FAILS as registered on the first X1 (both windows) — the registered miss stands; a construction
   failure of the REPLAY'S END TIME, not of the checkpoint, fixed and X1 re-run ONCE under §5 step 4:** with the
   replays run "to 0.064915 d" and "to 0.611093 d" (the windows' last chunk ends), rows 17–23 and 252–253 reproduce X0
   to the bit — every series, every attempt's iterate residuals (126 of 144 and 11 of 29 iterate records equal), the
   host run names — and the mismatch is confined to rows 24–25 and 254–255: the coupler's chunk rule caps the chunk
   at t_end − t, so the FIRST attempt of row 24 is 2.285e-3 d in the replay against 3.054e-3 d in X0 (row 254: 8.728e-3
   against 1.408e-2 d); iterate 0 then differs (1038 vs 1319; 181 vs 238) and everything after it. The chunk-start
   state is sufficient (the differing quantity is the chunk length, an input the window's end changed, not a state
   variable). Fix (`replay_end`): a replay runs to the first X0 chunk boundary at or after the latest first-attempt
   end among the window's rows (window A → the boundary t[27] = 0.067859 d; window B → t[256] = 0.631926 d, read from
   X0's archive by the driver), and R1 is read over the window's rows only (the replay's further rows are not
   compared). X4 is unaffected (its schedule is forced, no attempt is clipped); X3's span end
   (deviation 2) already clears the flagged row's own first attempt — its later chunks may still be clipped by the
   span end, an asymmetry noted in F1's reading (no pass / fail there). The first X1's readings are kept
   (`W4b1dd_gates_X1_first.json`, `W4b1dd_X1_first.json`); a second FAIL stops X3 and X4 as registered.
6. **2026-09-30, the replays' coupler ledger (found on reading X4's summaries, logged before T1 / F1 are read into
   the record; no gate uses it):** `run()` booked `runoff_out` / `subsurf_out` as the host's CUMULATIVE meters, which a
   restored host carries from the original run's start, so a replay's ledger residual is off by the runoff before the
   window (B_tight: `resid_over_rain` −978, `ledger_gap_m3` 3.9 m³ = the 0.6 d of storm runoff before 0.5995 d). The
   gates read per-chunk series (`runoff_rate`, `spill`, `network_inflow`, `exchange_rate`, the checkpoints' pending) and
   the host's own ledger (a fresh host's rows are the window's), so A1 / R0 / R1 / T1 / F1 are untouched. Fixed: the
   ledger books the meters relative to the run's start (a start of zero on a normal run: bit-identical); a test clause
   added. The archived replay summaries' `resid_over_rain` / `ledger_gap_m3` fields are void and are re-derived in the
   evaluator from the checkpoint's meters (`replay_ledger`), not re-run.
7. **2026-10-01, T1's reference (the Codex W4b-1d-diag review, `validation/sanity/W4b-1d-diag_critical_review__2026-09-30.md`,
   finding 1; found after the landing, the gate's status unchanged):** §3 T1 registered that an unconverged X4 chunk's
   reference is its minimum-residual iterate; the build books the LAST iterate (the coupler retains the last iterate run,
   and the evaluator's per-chunk comparison read `[-1]`), so the record's "against the best available iterates" was
   wrong. Measured from X4's archives (raw residual, tol 2e-5): row 17 minimum 0.222192 mm at iterate 4 against the
   booked last 0.313939; row 18 0.042422 at 26 against 0.376073; row 25 0.109364 at 31 = the last; row 254 0.077014 at 29
   against 0.083033. The window differences reported (exchange +39.470 mL in A, +1.556 mL in B, the others within 0.1 L)
   are the BOOKED LAST-ITERATE trajectories' and are relabelled so; **T1 stays FAIL-INCOMPLETE**. No trajectory is
   constructed from the minimum iterates after the fact (an earlier iterate's acceptance needs its consistent host,
   network, sub-model and pending state restored and propagated — a separate registration, only if a bound is ever
   required). The evaluator now reports the minimum-residual iterate beside the booked last (`unconverged_min_resid`;
   within these attempts the net accepted exchange of the two differs by ≤ 0.111 mL) and labels the reference
   (`reference`, `registered_reference`).
8. **2026-10-01, the replay ledger's migration (finding 2; no gate):** `replay_ledger` added the checkpoint's pre-window
   runoff + subsurface outflow to the archived residual unconditionally — right for the eight schema-1 replay archives
   (run before deviation 6's fix, which booked the host's cumulative meters) and a double count on any ledger the landed
   coupler writes (A_tight would read 0.062028089 m³ instead of 0.000217808; B_tight 3.872193473 instead of −0.000001845).
   Fixed: the coupler's ledger carries `runoff0`, `subsurf0`, `ledger_version = 2`; the evaluator migrates only a ledger
   without them and reports `migrated`; tested on a fresh and a legacy ledger with a nonzero baseline. The eight archived
   replays read as before (migrated once; gap to the host ≤ 7.7e-15 m³). The landing's `W4b1dd_gates.json` is kept as
   `W4b1dd_gates__landing_2026-09-30.json`; the regenerated file changes no gate value (fields added only).
9. **2026-10-01, the archive's proposal (finding 3; A1 unchanged — it counts records and the retained histories):** §2.1
   promised "the sub-models' proposal E, Ew, Ed, F per segment and the accepted exchange after the availability
   correction, the gap"; the build archived E / Ew / Ed / F AFTER `_correct`, which re-advances an availability-limited
   segment's wet model under the accepted net — the pre-correction proposal is lost on the 8 X0 records where the
   correction bound (row 4 a0 it1: `gap_m3` 399.825 mL with max|E − accepted| 1.1e-16 m³/d); the aggregate gap survived,
   its segment distribution did not. Further qualifications of §2.1's description: `contact` is the wet side's kind only
   (the dry part's follows the rule seepage where the wet fraction < 1, else noflow; the radial model's own per-step
   seepage → noflow re-solve is not archived); `s_sum` / `u_sum` are the layer-weight SUMS (the vectors follow from V_mid
   and the band geometry by `Coupler.layer_weights`, reconstructed to 0.0 against the archived sums); `network_full` is
   chain-wide. Fixed for every future archive (schema 2: `E_proposal` … `F_proposal`, `correction_applied`,
   `contact_dry`, `full_seg`, the schema written into `iterates.json`; a test with the correction binding on the mock).
   X0's archive is immutable and stays schema 1. X2's outer-switch readings for the four flagged rows are unaffected
   (Codex checked every segment: the discrete outer indicators, the inferred dry kinds and the per-segment full states do
   not change within any attempt; reproduced here — row 254's segment 18 is full throughout).
10. **2026-10-01, X4's schedule (finding 4; no gate value changes):** `gate_X4` built the forced schedule by subtracting
    X0's timestamps, so 12 of the 13 tight chunks' dt differ from the archived ones in their last bits (8 of 9 in window A, 4 of 4 in B; row 17:
    0.003271000000000003 against 0.003271 d; row 252: 0.0005500000000000504 against 0.0005499999999999999) — a
    perturbation the record's "the same chunk lengths" did not state. Fixed: the schedule reads the retained attempts'
    archived `dt` (`schedule_from_records`, checked to tile the window); the landed X4 is kept as run and labelled
    (`dt_from_timestamps`). Not re-run (no re-run without a registered change; the next experiment registers it).
    Codex's row-17 observation stands as a reading of the landed X4: the two runs' inputs at iterate 4 agree to 3.1e-14 m
    (far pressures) and 6.3e-16 m³/d (accepted exchange), their host outputs differ by 0.086791 mm, after outputs
    agreeing to ≤ 5.7e-14 m at iterates 0–3 (rounding-level, not bit-equal: corrected 2026-10-01, W4b-1d-tol prereg §7
    deviation 1) — sensitivity to a tiny numerical perturbation in that evaluation.
11. **2026-10-01, the first X1's native directories (the review's practical step 1):** the re-run of deviation 5 replaced
    `A_replay` / `B_replay` (the JSON readings were kept, the directories were not). Rule from here: a replay never
    overwrites an existing run directory — `_fresh_dir` moves it aside as `<tag>__superseded_<stamp>` (tested).
