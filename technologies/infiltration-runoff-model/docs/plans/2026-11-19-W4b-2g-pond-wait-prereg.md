# W4b-2g pre-registration — the sump-pond wait: a piece-wise drain on top of M47 (native runs)

**Date:** 2026-11-19, registered before any build or run.

**Parent:** W4b-2d (`docs/plans/2026-11-17-W4b-2d-delivery-prereg.md`; record `validation/sanity/W4b-2d_delivery__2026-11-19.md`, closed in
§13): registered row "not read", post hoc row "partial". M47 (same-chunk delivery) moved C_id's distance to Q 2.93-fold at 1.019 × the
cost, and its distance to Q about equals H's. Record §11 named the remaining delay: the starting-pond drain's wait of about one chunk.

**Registered on Arik's** "Pond-wait package (Recommended)" (2026-11-19). The order: this registration, a Codex review of it, the
amendments, Arik's call, the build (tests first), the runs, the readings, the record, Codex's landed review and Arik's call.

**Status:** DRAFT FOR REVIEW.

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

None yet.

## 9. What this does not establish

- That the pond-only drain per piece is the right physics: it is a numerical scheme for the same drain law.
- That the coupling interval of the exchange is or is not adequate: I2 attributes a share, it does not qualify an interval.
- Anything about other storms, soils or geometries.
