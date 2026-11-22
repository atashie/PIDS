# W4b-2g pre-registration — the sump-pond wait: a piece-wise drain on top of M47 (native runs)

**Date:** 2026-11-19, registered before any build or run.

**Parent:** W4b-2d (`docs/plans/2026-11-17-W4b-2d-delivery-prereg.md`; record `validation/sanity/W4b-2d_delivery__2026-11-19.md`, closed in
§13): registered row "not read", post hoc row "partial". M47 (same-chunk delivery) moved C_id's distance to Q 2.93-fold at 1.019 × the
cost, and its distance to Q about equals H's. Record §11 named the remaining delay: the starting-pond drain's wait of about one chunk.

**Registered on Arik's** "Pond-wait package (Recommended)" (2026-11-19). The order: this registration, a Codex review of it, the
amendments, Arik's call, the build (tests first), the runs, the readings, the record, Codex's landed review and Arik's call.

**Status:** DRAFT FOR REVIEW when committed (`74c8b5b`). **Amended 2026-11-19** on Codex's prereg review (§10; review `validation/sanity/W4b-2g_prereg_critical_review__2026-11-19.md`, untracked, sha256 3f68a792...: "Amend before building"). Where §10 and the text above differ, §10 governs: in particular the arms (§10-2), M49's contract (§10-3, §10-4), I2's statistic (§10-6) and the resources (§10-9). **Amended again 2026-11-19** on Codex's second prereg review (§11; review `validation/sanity/W4b-2g_prereg_critical_review2__2026-11-19.md`, untracked, sha256 084c0066...: "Amend again before building"). Where §11 and §10 differ, §11 governs. **Built** 2026-11-20 (§8-1). **Deviation §8-2** 2026-11-20 (Arik's "Post hoc reader", after G2's evidence check and before E). **LANDED** 2026-11-22: record `validation/sanity/W4b-2g_pond_wait__2026-11-22.md` -- registered row "not read" (my two registration errors, §8-2), post hoc row "read" (G2 and G4 "small residual distance" in every population). **CLOSED** 2026-11-22 (record §13, Arik's "Adopt G2, return to V4/V8"): G2's configuration adopted as the coarse-run default, with its tail as a known limit.

## 0. The question and the facts

**The question.** Of M47's remaining coarse-interval difference, how much is the sump-pond wait, and how much is the coupling interval
of the network and the wall exchange?

**The facts (from the archives, read only):**
- **F1, the drain law** (W4a §8.1 C3): drain = pond(t_k) / Δt + β Q̂, with β = 0 (the pond-only drain). The sink never asks for more than
  the water present at the chunk start. Its stated cost: "capture lags one chunk". The W3 rule (β = 1, a predicted arrival) over-drew in
  rain-off (H3, H3b): a sump cell collapsed, and the rejection ladder had to catch it.
- **F2, how the host books the drain.** `ParFlowHost` books `removed` = max(−top, 0) · Δt · area, the requested net negative flux, whether or
  not the pond held that water (`parflow_host.py:1021`). It flags a sump cell that ends a chunk with an empty pond under a negative flux
  (`dry_out`). A drain that asks for more than the pond holds would therefore pull soil water into the booked capture without an error.
- **F3, the landed arms.** C0, D80, D160 and D320 each have one chunk with `dry_out` = 19, near t = 0.25 d: chunk 74 of C0 and D80
  (0.0208 d), chunk 147 of D160 (0.0020 d) and chunk 293 of D320 (0.0010 d). Its starting sump pond (0.44–0.47 L) empties during the
  chunk. On D80's meter, the infiltration out of the pond in chunk 74 (0.4409 L) equals the drained volume, and no flow goes up from the
  soil: the registered drain took no soil water there. The fine arms' meters were not read for this.
- **F4, a constant-rate arrival drain cannot remove the wait safely.** Draining, at a constant rate inside chunk k, the water that arrives
  in chunk k has its fixed point at an empty pond at the chunk end (drain = (W_0 + A_k) / Δt gives W_end = 0). Every capturing chunk
  would then end dry, and arrivals late in the chunk would make the sink take soil water (F2). This registration does not test it.
- **F5, the delay model** (W4b-2d §10-7). With M47, the remaining delay of the captured water is the pond wait, about one host interval.
  D80's sump delay is about Δt_C; D160's is Δt_C / 2; D320's is Δt_C / 4 (Δt_C: C_id's interval). D80's distance to Q about equals H's
  (R6 = 1.003). D5's same-method distances halve with each halving of the interval (OBS 12.78 b, then 6.54 b).
- **F6, the restart machinery.** W4b-2u's M45 (`ParFlowHost.restart_split` = 2) runs a chunk as two native runs back to back with the same
  top flux, and books them atomically. R_h (two pieces at C_id's interval) cost 1.31 × C_id's wall (1,500 s against 1,149 s).

## 1. The method (M49, "the piece-wise drain")

A coupler option `drain_pieces=m` (default 1: the current scheme, bit for bit), with M47 on (`native_handoff="same"`).

1. **The pieces.** The host runs each coupled chunk as m native runs back to back (M45's machinery, generalized from 2 to m pieces on the
   base unit). The network solve, the sub-models, the wall exchange, its sources and the chunk schedule are unchanged: one coupled chunk.
2. **The drain per piece.** At the start of piece i, the sump cell's drain request is the pond-only rule on that piece:
   min(W_c(piece start) / d_i, cap_c), with d_i the piece's length and cap_c the chunk's cap (§10-1 of W4b-2d, at the iterate's network
   end state; under "axial", W4b-2d §12-1). The rain share, the return and the spill rule are applied per piece as now per chunk (the
   spill is what the piece's drain leaves above the rim). The drain never asks for more than the water at the piece's start (F1's
   property, per piece).
3. **The read-back.** The capture of the chunk is the sum of the pieces' read-backs (each piece: removed + min(pos, drain_i + spill_i) ·
   d_i · area − spill_i · d_i · area). M47 delivers it in the same chunk, with its carry, as now.
4. **The plan (M47's predictor).** Iterate 0 plans the first piece's pond-only drain plus the later pieces' starting ponds as the pond
   would be if nothing arrived. The iteration corrects it to the booked capture, as now.
5. **The rejection ladder.** A trip in any piece restores the whole chunk; every piece's drain is then scaled by the ladder's next scale.
6. **Not changed:** the drain law per piece (pond-only), the cap's formula, the spill and return rules, the sub-models, the host and its
   tolerances, the schedule, M44's per-chunk controls, M47.

The method shortens the sump wait from about Δt to about Δt / m. It changes nothing else of the coupling interval.

## 2. Arms and stages

| arm | coupled chunks | drain pieces | M47 | role |
|---|---|---|---|---|
| **G1** | C_id's (80) | 1 | same | the identity: equals W4b-2d's D80 bit for bit |
| **G2** | C_id's (80) | 2 | same | the sump delay of D160, with C_id's coupling interval |
| **G4** | C_id's (80) | 4 | same | the sump delay of D320, with C_id's coupling interval |

The references are W4b-2d's D80, D160 and D320 and W4b-2u's C_id and Q, read only, bound by their hashes. Each arm uses D80's settings
except `drain_pieces`.

**Stages:** B (the tests and the source closure); G1, its meter, I0 (the identity, before G2 and G4 run); G2, G4 and their meters (one at a
time, on AC under `caffeinate -s -i`, each a child process with a hard deadline); E; S. Every stage writes its record once.

## 3. The readings and the decision

Notation: X − Y on W4b-2u's reader (the parts and the comparisons, through W4b-2d's adapters), every item in units of its own budget b;
the OBS population is W4b-2u E's 1,640 comparable keys; the dense kinds are W4b-2d's four.

- **I0 (identity):** G1 equals D80 bit for bit (W4b-2d's D0 parts, with D80 as the reference).
- **I1 (the gates):** W4b-2d's D4 manifest on every arm (the run reached t_end, zero flags, the stream complete, strict M43, W4b-2f's Z
  gates on the three views with Z9 reported, V, M47's books), and the pieces: each chunk's pieces aggregate to its row (M45's identity),
  every piece's drain is at most its starting pond / d_i, and `dry_out` at a piece's end is reported per piece.
- **I2 (the pond-wait share, the main reading).** For each delay-matched pair (G2 with D160; G4 with D320) and each population: the
  eligible items have |D80 − Y| > b (Y the pair's M47 arm); ρ is the median over them of |G − Y| / |D80 − Y|. ρ ≤ 1/3: "the pond wait
  carries most of M47's coarse-interval difference"; ρ ≥ 2/3: "the pond wait carries little; the coupling interval carries the rest";
  between: "mixed". The maxima and counts above b are reported beside ρ. A population with fewer than 20 eligible items is reported only.
- **I3 (the distance to Q, reported):** max |G − Q| / b and the count above b for G2 and G4, against D80's (12.806 b, 403) and H's.
- **I4 (the cost):** each arm's stage wall against G1's, measured alone on AC.

**The decision row:** "not read" if I0 or I1 fails or an I2 reading is unread; else the I2 labels of G4 (OBS, then each dense kind) and
of G2, as read. There is no pass or fail on the physics: I2 locates the remaining difference.

## 4. Predictions (registered; separate from the readings)

| | prediction | basis |
|---|---|---|
| **P1** | I0 holds (bit for bit) | M49 with m = 1 is the M47 path |
| **P2** | I1 holds; no chunk needs more than 8 iterates | F1's property per piece; W4b-2d's at most 5 |
| **P3** | G4's OBS ρ ≤ 1/3 ("most") | F5: if the delay carries the difference, G4 ≈ D320 |
| **P4** | G2's OBS ρ ≤ 1/3 | as P3, against D160 |
| **P5** | G2's wall ≤ 1.4 × G1's and G4's ≤ 2.2 × G1's | F6 (two pieces: 1.31 ×) |

P3 and P4 are uncertain: the wall exchange also moves with the coupling interval, and the pathway report of W4b-2d shows that the first
wetting's exchange takes the timing water.

## 5. The tests (written before the code)

- Off is bit for bit: `drain_pieces=1` equals the code without the option (results, iterates, checkpoints; the golden fingerprints).
- The pieces: m pieces on the base unit; each piece's drain equals its starting pond / d_i (capped), by independent arithmetic on a mock
  host that ponds; the spill per piece; the return per piece; the read-back summed over pieces; full and partial acceptance.
- The books: M47's carry and residual with pieces; the totals; the ledger.
- The ladder: a trip in one piece restores the chunk and rescales every piece.
- Failures and rollback: a failure in any piece before the commit point restores the chunk start (M45's atomicity) and keeps the carry.
- Refusals: `drain_pieces` > 1 without M47, with `restart_split` > 1, with a schedule entry shorter than m base units.
- The driver: the arm adapters (G1, G2, G4 under D80's settings), I0 against D80, I1's piece checks, I2's ρ on constructed rows
  (equality at 1/3 and 2/3, fewer than 20 eligible items, missing or duplicate keys, nonfinite values, changed budgets), the decision
  rows, the predictions, the stage order, the deadlines.

## 6. Costs and conduct

- Native runs: G1 (about 20 min), G2 (about 26 min), G4 (about 40 min); hard deadlines 180, 240 and 360 min; at most 10 h in all. Meters:
  W4b-2u's M, 15, 15 and 30 min.
- `pmset -g batt` before every launch; AC only (a battery launch needs a logged deviation and Arik's explicit authorization);
  `caffeinate -s -i`. Tests first; no closure edit during B or a run; no commit between B and S; a stage failure is followed by a deviation
  and Arik's call; no record is rewritten; the archive is `~/parflow-runs/w4b2g/` (fresh).
- A Codex run is awaited by its sentinel file, never by a line in its log.

## 7. The carry list (W4b-2d record §10 and §12)

- W4b-2d's limits stand: Q is a fixed comparator, not a converged reference; the readers share their definitions with W4b-2u's (not an
  independent physical validation); W4b-2u's event censoring, host residual growth and restart limitations; W4b-1e's precedent is
  prescribed-mode only.
- W4b-2d's reader corrections are carried: the general deck gate for every arm; Z9 reported; D5-style readings refuse malformed
  populations; the convergence residual read as §10-2's clipped rule, with the debt check apart.
- The child process's caffeinate reading (W4b-2d record §3) is recorded as it is, with the parent's assertion.

## 8. Deviations

None before B. The build readings follow.

### 8-1 Build readings, before B (2026-11-20)

Made during the build, before B and before any native run. None changes a registered threshold, arm or reading.

1. **My error, found by a test:** the host's m-piece commit (`7b89f96`) was made after W4b-2u's two U3 tests only. The full
   `test_w4b2u.py` run then found U23 failing: `_run_split` no longer reached the `_aggregate_pieces` seam that U23 replaces. Fixed in
   `02a0fdb` (two pieces call `_aggregate_pieces` again); every W4b-2u test passes.
2. **A test of mine corrected before the code:** G9 first assumed a `no_solve` record of the form {pass_, converted}. W4b-2u's real
   record is {n, all_ok, uses} (read from W4b-2d's `W4b2d_M2_D320.json`, n = 1). "Zero converted terminal steps" (§11-3) is n = 0 with
   all_ok; a missing `no_solve` fails.
3. **The pieced arms' booked native runs** come from W4b-2u's own reader through its R_h path (the piece rows); R_h's tables (one coupled
   chunk per parent, the host cap C_id's) equal C_id's. Their decks go through `deck_gate_g`, W4b-2u's gate for m pieces, equal to it on
   R_h's and C_id's archived decks (a test).
4. **W4b-2u's clock reading** (a one-piece step model) is an audit label, not a gate. For the pieced arms it is kept from raising; its
   label is reported as it comes.
5. **P6's dense maximum** is the largest of the four dense kinds' maxima, for each m.
6. **The decision row** reads "not read", "read", or "unscored (insufficient eligible items) in part" with the labels per G arm and
   population beside it.
7. **The mechanism reports** (§10-9) are W4b-2p's pathway reader on G4 − R4, G2 − R2 and R4 − G1 through the views (net partitions).
8. **A test hook:** `stage_run(..., child_cmd=...)` (a test's toy child) skips the parent's freeze check; the real child checks it again
   before any run.
9. **The manifest** binds 60 source files and 611,465 comparator files (W4b-2d's D80, D160 and D320 with their meters and records, and
   W4b-2d's own comparators). It builds in about 94 s and verifies in about 36 s.

### 8-2 The post hoc readers E2 and S2 (Arik's call, 2026-11-20, before E)

I found this after G2's run and its meter, before E. The finding came from a read-only evidence check of G2 that writes no file.
Arik chose "Post hoc reader": R4, G4, their meters, E and S run unchanged, and the registered decision row stands as E and S read it.
The cause is two of my registration errors:

1. **A5's meter identity is not carry-aware.** W4b-2v's A5 compares the booked T (the delivered view) with the metered T (the
   captured meter, through `cap_src`). Their difference is M47's pending carry c. In G2, T_booked − T_metered = −c on every row at
   every endpoint, to 2e-17 m³. G2's carry is not zero: its maximum is 8.65e-08 m³ per segment, below tol_cap (1e-7 m³). It is
   nonzero at 48 of 81 boundaries and zero at the end. In the refresh mode the capture depends on the iterate, so M47 converges to
   within tol_cap and not exactly. In every W4b-2d arm and in G1 and R2 the carry is exactly 0, so A5 held there. In G2, A5 fails at
   four storm endpoints (3.9e-12 to 7.1e-08 m³ against 1e-12 m³). G2 is then "incomplete (meters)", every P item is unread, I2 is
   unread, and Z9 stops on the missing values.
2. **Z4's coarse drain-law clause cannot hold in the refresh mode.** W4b-2l's Z4 requires the chunk's capture to equal the sump pond
   at the chunk's start. In the refresh mode each piece drains its own starting pond. That pond includes the water that arrived in the
   earlier pieces (§1, §10-3), so the clause fails by design (G2: 0.000294 m³). The refresh mode's own law is I1's per-piece law: each
   piece's withdrawal is within its starting pond and within its request. This law passes on G2.

The post hoc readers have tests that I write before their code. They stand beside the registered E and S, not in their place:
- **A5′.** At each endpoint boundary i: the maximum over rows of |T_booked − T_metered + c_i| ≤ 1e-12 m³, where c_i is the archived
  `seg_carry` at i. A missing carry record, a shape difference or a nonfinite value fails A5′. With c = 0, A5′ is the registered
  identity. The OBS values do not change. The carry is reported beside tol_cap. M47's books item (in D4, registered) stays the
  carry's gate.
- **Z4′ (the refresh arms only).** Z4 without its coarse clause. Every other clause stays: the retained coverage, the scale index 0,
  no binding cap, and the removal-to-capture booking. G1 and the restart arms read Z4 as registered.
- **E2 and S2.** E's and S's readings with A5′ and Z4′ for this package's arms. The archived comparators are read as E read them.
  The populations, the thresholds, the labels, the predictions and the decision rule do not change. Both records are labelled post
  hoc. The mechanism reports read Z4′ for the refresh arms.
- **B2.** It runs the package's test files only, after a check that the shared run path has not changed since B. B's network and
  cases results stand. Its manifest binds the source, the comparators and this package's own archive as E read it.

The record gives the registered row and the registered prediction scores, and the post hoc ones beside them. I wrote this section after the registered
E and S ran (2026-11-20). S reads "not read": I1 fails on Z for G2 and G4, and I1 passes for G1, R2 and R4.

## 9. What this does not establish

- That the pond-only drain per piece is the right physics: it is a numerical scheme for the same drain law.
- That the coupling interval of the exchange is or is not adequate: I2 attributes a share, it does not qualify an interval.
- Anything about other storms, soils or geometries.

## 10. Amendments before the build (Codex's prereg review, 2026-11-19)

Codex reviewed the draft at `74c8b5b` (`validation/sanity/W4b-2g_prereg_critical_review__2026-11-19.md`, untracked, sha256
`3f68a792...`): **"Amend before building."** These amendments are registered before any build. Where §10 and the text above differ, §10
governs.

### 10-1 F1–F4, corrected (review 1)

- **F1** is a property of the requested volume: with β = 0 the requested drain over a chunk (here, over a piece) cannot exceed its
  starting pond. It says nothing about where the removed water comes from. W4a's own later note (§8.5) says that its zero-by-construction
  policy diagnostic does not measure soil extraction.
- **F2:** `removed` is the requested net negative flux. The drain is a volumetric sink in the top soil cell, so the host **can book
  extraction supplied by soil without a provenance error**. Other arrivals can supply the sink, and solver failures or the policy can
  intervene.
- **F3** (the review's RD-F reproduces the four dry-out chunks: C0 and D80 chunk 74, D160 chunk 147, D320 chunk 293, each with 19 cells).
  The stored step-by-row meters of these chunks have no negative infiltration. In D80, 313 step-by-row entries ask more of the sink than
  the infiltration of the same step (by more than 1e-10 m³; 0.2023 L in all); earlier infiltration covers them, and the cumulative
  infiltration covers the cumulative drain in every row, to round-off. **This shows a net surface-supply balance, not the identity of
  the water that the sink removed from the soil cell.**
- **F4** is a conditional balance identity: W_end = W_0 + A − D Δt = 0 holds when no other net pond gain or loss acts, and safety needs the
  cumulative balance to stay nonnegative throughout the chunk. Late arrivals can break that; uniform arrivals need not. This registration
  does not test the arrival drain.

### 10-2 Restart controls; the matching qualified (review 2)

- **The arms become:**

  | arm | pieces | the drain in each piece | M47 | role |
  |---|---|---|---|---|
  | **G1** | 1 | the chunk's (pond-only) | same | the identity with D80 |
  | **R2** | 2 | the chunk-start drain, held for every piece | same | the restart control for G2 |
  | **G2** | 2 | refreshed per piece (M49) | same | the treatment |
  | **R4** | 4 | the chunk-start drain, held for every piece | same | the restart control for G4 |
  | **G4** | 4 | refreshed per piece (M49) | same | the treatment |

  The R arms run the same piece boundaries and restart machinery as their G arms, with every prescribed flux rate of the chunk held for the
  whole chunk. R_m − G1 reads the restart effect; G_m − R_m reads the refreshed drain.
- **F5 is a hypothesis, not a fact.** G2 and D160 (G4 and D320) are matched only in **ideal mean delay** (constant durations, uniform
  arrivals, full starting-pond capture: W4b-2d §10-7's assumptions). M47 spreads G's capture over the whole coarse chunk, while the fine
  arms spread theirs over fine chunks and update the network, the contacts and the exchange at each fine boundary. Under uniform
  arrivals and coarse uniform delivery, the four cohorts of G4 have delays 3Δ/8, Δ/8, −Δ/8 and 5Δ/8 (the review's RD-D), against Δ/4 for
  every cohort of D320. G4 can credit some water before it arrives.
- **The reading is the response to a numerical intervention**, not a uniquely separated physical contribution.

### 10-3 M49 as an executable contract (review 3)

- **Units.** W_c is the sump cell's pond depth [m] (`host.pond`). The drain rate of piece i [m/d] is s · min(W_c(piece start) / d_i,
  max(cap_c, 0)), with s the policy scale (1, 0.5 or 0).
- **The piece boundaries** are the references' recursive halving: W4b-2u's `fine_schedule(durs, m)` on each coarse chunk (m = 2: ⌊n/2⌋ and
  n − ⌊n/2⌋ base units; m = 4: each half halved again). Every coarse chunk is at least 1,736 base units long.
- **The frozen coarse cap.** cap_c is computed once per iterate as now: its denominator is the coarse chunk's Δ, at the iterate's network
  end state, with the iterate's accepted exchange under "axial". The same rate bound applies in every piece. Replacing Δ by d_i would offer
  the same network storage repeatedly.
- **The forcing per piece.** The rain share, the return rates and the exchange-source rates are fixed over the chunk, as computed now, and
  integrated over each d_i. The drain and the spill are recomputed from each piece's starting pond. The rim is chosen as now, from the
  unscaled capped request: d_s_full when that request · d_i < W_c(piece start) · (1 − 1e-9), else d_s.
- **The combined withdrawal.** For every piece and sump cell, (drain_i + spill_i) · d_i ≤ W_c(piece start) (with a nonnegative rim). This
  is a checked invariant.
- **The read-back per piece.** Each piece is checked as `_readback` checks a chunk (the removed volume within the request; no negative
  capture). Its capture is removed_i + min(pos, drain_i + spill_i) · d_i · area − spill_i · d_i · area. The chunk's capture and spill are
  the sums. Applying the single-chunk formula to averaged rates is wrong and is not used. `q_hat` takes the chunk's summed books and the
  chunk's pond change.
- **The exports.** The first piece's starting pond, the last piece's end state and terminal rates, and the sums of the additive quantities.
  Rate fields that the existing records hold are duration-weighted means, named so. Every piece's starting pond, request, cap, scale,
  positive flux, spill and read-back go into the iterate record and into `coupled.npz` (new keys only when m > 1).
- **The narrower statement.** M49 keeps the coarse coupling schedule (the network solve, the sub-models, the exchange and its sources per
  coarse chunk). It changes the host's restart cadence, the drain forcing, the spill opportunities and the pressure observations that the
  policy reads.

### 10-4 The predictor, the ladder, the transaction and the restarts (review 4)

- **The predictor** (iterate 0) per sump cell is an algebraic recurrence over the pieces with no arrivals, no infiltration and no
  spill-chain transfer: W_1 = W_c(t_k); drain_i = min(W_i / d_i, max(cap0_c, 0)); spill_i by the rim rule; W_{i+1} = W_i − (drain_i + spill_i)
  · d_i. P = Σ_i drain_i · d_i · area. cap0 is M47's chunk-start cap (with the last booked exchange under "axial"). P is a predictor only:
  later arrivals and iterate-dependent caps change the capture.
- **M47's iteration is unchanged:** the checked, unrelaxed capture update; the capture residual apart from Aitken; the clipped residual
  and the separate debt check; the commit of the evaluated delivery. More pieces can change the capture-feedback map; nothing guarantees
  convergence, and the cap oscillation of W4b-2d §11-1 stays possible.
- **The policy ladder.** A trip in any piece (a drained sump cell's top cell below p_trip at that piece's end) restores the whole
  evaluation to the chunk start and reruns every piece at the next scale, every pond-dependent request recomputed. A trip that survives
  the last scale is accepted and counted, as now. The native solver's retry ladder (per native run) is separate and unchanged.
- **The transaction.** From the first piece's start to the chunk's read-back, any exception restores the chunk-start host (by its
  snapshot, unconditionally, also after an early state change) and the sub-models, and keeps the incoming carry. After the logical commit
  point (W4b-2d §11-3) a failure stops the run.
- **Checkpoints** are at coarse boundaries only. They carry `drain_pieces` and the mode ("refresh" or "restart"); a checkpoint with another
  value is refused; the m = 1 schema is unchanged. The last piece's pressure and its last native step seed are carried as M45 carries
  them; the schedule and M44's controls are re-indexed from the restart chunk. M44's parent host cap applies to every piece, and each
  piece's step seed comes from its actual predecessor.
- **One host mechanism.** The host runs m pieces in either mode; M45's `restart_split` = 2 is its restart mode at m = 2. M47's refusal of
  `restart_split` > 1 is replaced by an explicit contract: M47 accepts this mechanism at m ∈ {2, 4} in either mode, and refuses any other
  combination.

### 10-5 The piece-aware readers and meters (review 5)

Registered before the build, with tests:
- the host's aggregation of m pieces (additive terms summed; the first piece's starting state, the last piece's end state and native
  identity; `dry_out` per piece);
- W4b-2u's deck reader for m pieces (the durations by the recursive halving; for every piece i ≥ 1, its initial pressure is piece i − 1's
  output);
- the meter for every pieced arm: `piece_rows` (not only for "Rh"), the m piece meters aggregated per coupled chunk, and the corrected
  terminal no-solve rule (W4b-2u §8-7's M2) prospectively for every arm of this package;
- the completeness, ordering, predecessor, source-file, clock and aggregation checks for the retained and the discarded evaluations;
- I1's per-piece archive fields (§10-3), so that its inequalities are read from the archive, not from the aggregate rows;
- `dry_out` reported, not invalid (G1 must reproduce D80's chunk 74). A per-piece balance diagnostic is reported for every sump cell: the
  sink's volume against the infiltration out of the pond, per step and cumulatively (as §10-1's F3).

### 10-6 I2, a residual-distance statistic (review 6)

- **The populations are frozen before any G or R arm runs:** the eligible sets of D80 − D160 and D80 − D320 (|D80 − Y| > b; the review's
  RD-P: OBS 413 and 505; V_F rows 23,760 and 29,857; V_F totals 1,256 and 1,535; depth rows 26,381 and 32,224; depth means 1,375 and 1,713),
  their canonical keys and their budgets, by hash.
- **Signed progress** s_j = (D80_j − G_j) / (D80_j − Y_j). The item ratio is |1 − s_j|, and ρ its median over the eligible items.
- **Labels (descriptive, declared):** ρ ≤ 1/3 "small residual distance"; ρ ≥ 2/3 "large residual distance"; between, "intermediate". A
  small ρ means that G is close to Y for the typical eligible item. It is not a fraction of water and not a causal decomposition.
- **Reported beside ρ:** the share of items with s_j < 0 (the wrong direction) and with s_j > 1 (an overshoot), the quantiles of s_j, and
  the maxima and the counts above b over both the eligible and the full populations.
- **The controls in the same form:** ρ of R_m against Y, and the restart effect R_m − G1 and the refresh effect G_m − R_m (maxima / b and
  counts, per population).
- The OBS and each dense kind are labelled apart. No overall percentage; G2 and G4 are not independent replications. The 20-item floor is
  a descriptive convention: the dense samples and the related OBS items are dependent.

### 10-7 The scoring and the unread rules (review 7)

| input | rule |
|---|---|
| a missing, duplicate, unexpected, nonfinite or incomplete key; a changed or nonpositive budget | the affected reading is **unread**, before the eligibility filter |
| I0 and I1 | must pass on evidence; missing evidence makes the decision "not read" |
| a valid population with fewer than 20 eligible items | **unscored (insufficient eligible items)**, apart from malformed input; shown so in the decision row |
| I3 | its populations named (OBS and each dense kind); read or unread apart from I2; the quoted D80 numbers (12.806 b, 403) are OBS only |
| I4 | the stage wall from before the host's construction to after the arm's record is written (W4b-2d's timer), discarded work and retries included; meters and B reported apart |
| a prediction | hit, miss or unscored from its own dependencies; an incomplete run is not an efficacy miss |

- **I0** is W4b-2d's D0 with its frozen exemptions (wall times, timestamps, provenance, the stream header's prereg, arm, change and
  creation time), with D80 as the reference: the scientific arrays, the checkpoints, the iterate values, the native evidence and the meter
  results equal. The separate m = 1 regression test against the code before the option stays.
- **H** is bound as a reference (I3 uses it): D80 − Q is 12.805833 b with 403 items above b; H − Q is 12.810423 b with 496 (RD-R).
- **P2 reworded:** I1 holds on every arm and no chunk is flagged; the iteration counts are reported (the configured maximum is 8).
- **P6 (new): the restart effect is small:** max |R_m − G1| / b ≤ 0.1 on the OBS items and ≤ 0.2 on each dense kind, for m = 2 and 4. Basis: R_h − C_id
  was 0.011 b (OBS) and 0.033 b (dense) in W4b-2u (two pieces, the lag).
- **P3 and P4** are reworded to the new labels: G4's (G2's) OBS ρ is a "small residual distance".

### 10-8 The tests and the order (review 8)

- **Tests, in addition to §5:** unequal recursive pieces; invalid piece types and counts; the parent's caps kept for every piece; the native
  step carried; binding axial caps; rain and returns to both destinations; spill chains; partial acceptance; flux signs changing between
  pieces; later arrivals and exchange-dependent capture; positive and negative carries, clipping, the debt and an expected
  nonconvergence; failures before a piece row exists, in later pieces, in the aggregation, the read-back and the publication; the
  checkpoint suffix equivalence; four-piece deck and meter completeness; rejected evaluations; the terminal no-solve handling; malformed
  populations before any deduplication; the restart-control invariants; signed-progress examples with overshoot; unread propagation. The
  predictor and the evaluated capture are checked against **different independent arithmetic oracles** (W4b-2d §11-1's lesson).
- **The order:** B → G1 → its meter → I0 and I1(G1), both required → R2 → G2 → R4 → G4 (each with its meter, one at a time) → E → S.
  The treatment's efficacy does not gate a later valid arm.

### 10-9 Enforceable resources; the carry list complete (review 9)

- **The native allowance is 10 h, enforced cumulatively:** each launch's hard deadline is the smaller of its arm's cap (G1 180 min; R2 and G2
  240 min; R4 and G4 360 min) and the allowance left; a running child is terminated when the allowance ends. Expected: about 2.5 h. The
  meters are outside it: M2 for every arm, deadlines 15, 15, 15, 30 and 30 min (105 min at most). R_h's ratio (1.31 ×) is a planning
  precedent, not evidence for M47 with four pieces.
- **Conduct carried from W4b-2d:** fresh directories and record refusals; the run lock; the disk checks (50 GB at launch, the 20 GB
  chunk-end stop); process-group deadlines with the termination recorded; the source, executable, library, configuration and comparator
  hashes; the manifest verified at each stage's start, with the end checks recorded; the test source closure frozen **before** B's suites
  and verified after (W4b-2d built B's manifest after its suites); Codex awaited by its sentinel; the child's PID assertion check kept
  apart from the evidence of the parent's caffeinate protection.
- **The qualifications carried:** W4b-2d's registered row "not read" and post hoc row "partial", its failed records kept; Q a fixed,
  cross-method comparator; "about H's distance to Q" one statistic, not an equivalence; the P11 and P12 misses and the mixed later
  predictions; event censoring, host residual growth, the I_Q, old T_Q and restart limitations; the shared reader definitions (not an
  independent physical validation); the prescribed-mode-only precedent; the pathway results as net partitions.
- **The mechanism reports (reported, never clauses):** the first wetting, the transitions and onsets, the named peaks and windows, the
  piece boundaries, rain-off and dry-out, binding caps, policy scales, spills and returns, with "unread (applicability)" where their
  assumptions fail. Residual-distance medians alone do not explain why an arm moved.

## 11. Amendments before the build (Codex's second prereg review, 2026-11-19)

Codex reviewed the amended registration at `fed226f` (`validation/sanity/W4b-2g_prereg_critical_review2__2026-11-19.md`, untracked,
sha256 `084c0066...`): **"Amend again before building."** First-round amendments 1, 6 and 9 are resolved, 5 and 8 resolved as
specifications, and 2, 3, 4 and 7 partly. These amendments are registered before any build. Where §11 and §10 differ, §11 governs.

### 11-1 The two modes, separate formulas (review 1)

| | refresh mode (G2, G4) | restart mode (R2, R4) |
|---|---|---|
| the drain and spill | per piece, from the piece's starting pond (§10-3) | once per evaluation and policy scale, from the chunk-start pond with Δ (the current coarse rule: the capped request, the rim, the scaled drain, the spill and its chain), then held for every piece |
| the predictor | §10-4's recurrence over the pieces | M47's coarse predictor, unchanged |
| the invariants | (drain_i + spill_i) · d_i ≤ W_c(piece start), per piece | the coarse requested-volume bound (drain · Δ ≤ W_c(chunk start)) and the held rates (every piece's top flux equals the chunk's) |
| a later piece's pond deficit | cannot be requested | reported by the per-piece balance diagnostic (§10-5), never refreshed |

With m = 1 both modes are the current scheme.

### 11-2 The policy observes the chunk end only (review 2)

In both modes the rejection policy keeps its current rule: it reads the **last piece's end pressure** of each drained sump cell, with the
existing net-flux predicate (the cell's top flux in the last piece < 0, and its top pressure < p_trip). An intermediate piece's pressure
never trips; every piece's end pressure is reported (an audit). R − G1 then reads the restart cadence only. G − R reads the registered
refresh, with its spill and its consequences for the policy. On a trip, every piece is rerun at the next scale (§10-4), in either mode.

### 11-3 I0's meter part with M2 against D80's M (review 3)

Every arm of this package uses M2; D80's archived meter is M. M2 adds a `no_solve` record. **I0's meter part passes** when G1's M2
reports zero converted terminal steps (its `no_solve` check passing), and every other record field and every meter array equals D80's M;
then the `no_solve` field's presence in G1 against its absence in D80 is the only exempt difference. A nonzero conversion makes the
meter part a readable failure. (The review's RD-I0: D80's booked meter runs have zero converted terminal steps.) No other evidence of
terminal-step validity is exempt.

### 11-4 Checkpoints and the option mapping (review 4)

| checkpoint | run with m = 1 | run with m > 1 |
|---|---|---|
| untagged (legacy, including W4b-2d's) | accepted (the current scheme) | refused |
| `drain_pieces` and `mode` equal to the run's | accepted | accepted |
| either tag different, missing on one side or malformed | refused | refused |

- A resumed run starts its host's row history empty (`restore_from`, as now); its piece records are indexed from the restart chunk. A
  resumed run is required to equal the uninterrupted one on the booked series and checkpoints from the restart chunk on; archive-history
  equivalence (the discarded evaluations before the restart) is not claimed.
- **The mapping:** the legacy `restart_split = 2` is the restart mode at m = 2. Giving both `restart_split` and `drain_pieces` with
  values that disagree is refused. §5's refusal of "`drain_pieces` > 1 with `restart_split` > 1" is superseded by this rule.

### 11-5 The predictions' dependencies (review 5)

| | hit | miss | unscored |
|---|---|---|---|
| **P1** | I0 read, every part passing | I0 read with a readable mismatch | any part of I0 unread |
| **P2** | I1 passes and no chunk is flagged, on all five arms | a readable I1 failure or a flag on any arm (also when another arm is unread) | otherwise |
| **P3 / P4** | G1's I0 and I1 pass, G4's (G2's) I1 passes, its OBS I2 is read with at least 20 eligible items, and ρ ≤ 1/3 | the same prerequisites with ρ > 1/3 | a prerequisite unmet or the OBS I2 unread or insufficient |
| **P5** | both stage timings complete (the child exited normally, not terminated; its records complete; AC at both ends), and the ratio within the limit | the same with the ratio above the limit | a timing incomplete or terminated, or the conduct evidence missing |
| **P6** | G1, R2 and R4 valid (I0 or I1 passing), the full OBS and dense populations of R2 − G1 and R4 − G1 read, and every maximum within its bound | the same with any maximum above its bound | any of these unread |

- **The decision row's "an I2 reading"** means the G arms' ρ readings (OBS and each dense kind). The controls' statistics are reported;
  they do not make the decision row unread.
- The driver's scorer is new for this table: W4b-2d's scorer is not reused unchanged (it maps a gate's "fail" to a miss and scores the
  cost without checking completion).

### 11-6 Tests, added (review 6)

Before any native run, in addition to §5 and §10-8: the restart mode's held forcing with a later piece's pond deficit (reported, not
refreshed); the two predictors under a binding cap and a spill; an intermediate-only pressure dip (no trip) and the net-flux predicate;
M2 against M with zero conversions (I0's normalization) and with one conversion (a readable failure); legacy, missing, malformed,
cross-mode and cross-count checkpoints; the resumed run's piece-record indexing; the P1–P6 table, including terminated runtimes and
mixed failure and unread states; launches whose deadline is the remaining allowance, and an allowance that expires during an active
child (W4b-2d's driver refuses a launch whose full cap exceeds the remainder; this package's driver sets the smaller deadline instead).
