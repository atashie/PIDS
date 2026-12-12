# W4b-3d pre-registration — M47's capture iteration at A3's full drywell (archive first)

**Date:** 2026-12-10, registered before any build, reading or run of this package.

**Decision.** Arik, 2026-12-10: "A3 capture diagnostic". W4b-3c closed (record `validation/sanity/W4b-3c_late_flags__2026-12-10.md` §0,
§4, §11, §12): A3's late flags are capture-limited at the full drywell -- the heads converge at every refinement depth while M47's capture
residual stays above its tolerance. This package reads why, from W4b-3b's attempt-3 archive, with M47's own per-segment books. It replays
one chunk per A3 lineage only to test the two controls that the reading names. It changes no model default and adopts no configuration.

**Parents.**
- W4b-3c (prereg `docs/plans/2026-12-07-W4b-3c-late-flags-prereg.md`; record above): the lineages, the attempts' summaries, the replay
  machinery (start projection, G3-flag, gate I) and the carry-forward list (j)–(o) of its record §11.
- W4b-2d (prereg `docs/plans/2026-11-17-W4b-2d-delivery-prereg.md`; M47, "same-chunk delivery"): the plan P, the delivery A = max(P + c, 0)
  at the first evaluation, the target max(R + c, 0), the capture residual max over segments of |A − target|, the unrelaxed update.
- W4b-2g (M49, the two-piece refresh drain) and W4b-3b (G3 = G2r + M50 + M51; attempt 3's archive `~/parflow-runs/w4b3b_a3/`).

**Status:** DRAFT FOR REVIEW when committed (`c2c1f33`). **Amended 2026-12-10** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Amended again 2026-12-11** on Codex's second prereg review (§12; "Amend again before building"); §12 governs over §11 and the text above. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
(tests first), B, stage A (archive), stage B (one-chunk replays), the readings, the record, Codex's landed review, Arik's call.

## 0. What I know before this registration

**From W4b-3c's record:** in A3's three flagged lineages (roots 102, 108, 114), every attempt on the seven flagged paths ends with r ≤ 1
and c above 1e-7 m³ (the quarters' c 2.1e-7 to 2.4e-6 m³); the combined M47 limiters name `capture:0` to `capture:4`; the drywell (segment
20) is full (fill 1.0) at every flagged commit; the heads' limiters are on channels and once on the drywell. Halving the parent raises R
(ρ1 1.6–1.8 through a first child); halving the child lowers it (ρ2 0.08–0.33). No projection was supported; no finer tile ran.

**From the code (no archive value):** under M47 (`coupler.py` 2368–2428, 1303–1370), the first evaluation delivers A = max(P + c, 0) per
segment, P the plan at the chunk-start state (per sump cell min(pond / dt, cap) · dt · area, the cap from (V_max − V) / dt and the
segment's outflow, under the axial law the links' net outflow and the last exchange; with the two-piece refresh, per piece); every later
evaluation delivers the previous evaluation's target A ← max(R + c, 0), unrelaxed (ω = 1), while the heads are Aitken-relaxed; the chunk
converges when r ≤ 1 and max_seg |A − target| ≤ 1e-7 m³; the committed carry is c + R − A.

**A feasibility check (structure only):** every evaluation's `m47` block holds per-segment lists (21 each) `delivered_m3`, `capture_m3`,
`carry_in_m3`, `target_m3`, `plan_m3`, `drain_evaluated_m3`, and the scalars `cap_resid_m3`, `converged_capture`, `limiting`; records also
hold `full_seg`, `network_full`, `wl` (with `slices`, `branch`), `omega_in`, `omega_out`. No value of these was read.

## 1. Questions

- **Q1 (archive):** at each evaluation of A3's flagged attempts, which segments carry the capture gap |A − target|, and how do A, R and the
  target move from one evaluation to the next?
- **Q2 (archive):** the capture map's slope. Under M47's update A_{i+1} = target_i, the gap changes by g_i = (R_{i+1} − R_i) / (A_{i+1} − A_i)
  per segment. Is |g| ≥ 1 (the unrelaxed capture iteration cannot contract), near 1 (it contracts too slowly for eight evaluations), or
  well below 1 (the gap is held by something else)?
- **Q3 (archive):** is the host's capture at the gap segments limited by the planned cap (the network's room), so that R depends on A
  through the segments' fill?
- **Q4 (replay):** on each A3 lineage's first flagged quarter, does a relaxed capture delivery converge, and does a larger iteration budget?

## 2. The material

- **The archive, read only and sealed:** `~/parflow-runs/w4b3b_a3/A3` (and A1, A2 for controls), as in W4b-3c.
- **The populations:** (F) the evaluations of every attempt on A3's seven flagged paths (W4b-3c's lineages 102, 108, 114); (C1) A3's
  committed unrefined depth-0 attempts whose start lies in [0.29, 0.3148] d (the window of the late flags, before and between the
  flagged lineages; the drywell's fill there is a reading, not assumed) as converged controls; (C2) A2's refined lineages (capture under refinement without a full drywell). Frozen by attempt id in
  stage A's record before any feature.
- **The new archive:** `~/parflow-runs/w4b3d/` (fresh). Every record is written once.

## 3. Stage A — the archive reading (no model run)

**A-1, per evaluation and segment:** A (`delivered_m3`), R (`capture_m3`), the target, the carry, the plan, the gap A − target (signed) and
|A − target|; `full_seg`, `network_full`; the drywell's head and seepage masks (`wl.slices` and their complement); the head residual r.

**A-2, per attempt:** the gap segment (the largest |A − target| on the terminal evaluation, ties to the lowest index) and its gap
trajectory; per gap segment and evaluation pair, the slope g_i = (R_{i+1} − R_i) / (A_{i+1} − A_i) when |A_{i+1} − A_i| > 1e-9 m³ ("undefined"
otherwise); the attempt's slope G = the median of its defined g_i over its last four evaluations; the sign pattern of the gap.

**A-3, the reading per flagged attempt** (in this order):
- **"capture map unstable"** if |G| ≥ 1;
- **"capture map slow"** if 0.8 ≤ |G| < 1;
- **"capture map contracting"** if |G| < 0.8 and the gap still exceeds the tolerance (the gap is held by something other than the update);
- **"not read"** if G is undefined.

**A-4, the cap test (Q3):** at the gap segment, whether the evaluated capture equals the planned cap's bound (R within 1e-12 m³ of the
cap-limited plan for every sump cell at its pond) on the terminal evaluation, reported as "cap-bound" or "pond-bound".

**A-5, the controls:** the same features on C1 and C2.

**A-6, the supplement W4b-3c's review asked for (its finding 5):** for A3's flagged lineages, the per-evaluation head and capture series,
the relaxation factors, the switching inventory, the drywell mask complements, family-change marks, and the controls' host censuses.

**G-A:** W4b-3c's G-A as corrected by (j): the required fields present, the flag/R consistency, contiguous evaluations, terminal events.

**Stage A's record** is written once and committed with a stage A note before any replay.

## 4. Stage B — one-chunk replays (bounded)

For each A3 lineage (102, 108, 114): the first committed flagged quarter, whose start is the lineage parent's start (its first child's first
quarter), from the projected start checkpoint (W4b-3c's `c{k+1}`), under G3-flag, in a fresh directory:
- **B0, identity:** the quarter's archived length; gate I (W4b-3c's, as corrected by (k), (l)) against the archived quarter (offset 16).
- **BR, relaxed delivery:** a new opt-in M52 (`feedback["capture_relax"] = ω`): later evaluations deliver A_{i+1} = A_i + ω (target_i −
  A_i) with ω = 0.5; ω = 1 is M47 bit for bit (a build gate). Nothing else changes.
- **BM, budget:** max_iter 32; nothing else changes.

**Success** of BR or BM = the quarter commits unflagged (r ≤ 1 and the capture gap ≤ 1e-7 m³). **The reading per lineage:** "relaxation"
(BR succeeds, BM does not), "budget" (BM succeeds, BR does not), "either", "neither", "unread" (B0 fails gate I), "censored" (a deadline).
A model failure inside a replay is its reading ("aborted"); any other exception a crash (Arik's call).

## 5. Predictions (registered; separate from the readings)

| | prediction | basis | hit | miss | unscored |
|---|---|---|---|---|---|
| P1 | every A3 flagged attempt reads "capture map unstable" or "capture map slow" | the unrelaxed update near the full drywell's cap | all read so | any read otherwise | otherwise |
| P2 | at least 5 of the 7 flagged quarters are "cap-bound" | the cap from V_max − V at the full drywell | ≥ 5 read so | ≥ 3 read "pond-bound" | otherwise |
| P3 | every replayed lineage reads "relaxation" or "either" | P1 | all so | any "budget" or "neither" | none read |

A demonstrated failure is a miss before any "unscored".

## 6. What is built (tests first; mock tests without ParFlow)

**First, W4b-3c's carry-forward (j)–(o)** (record §11), each with its test before the code. **Then:** M52 in the coupler (opt-in, default
off; ω = 1 bit for bit with M47; the mock RC chain test of W4b-3c's (h) extended); the stage A readers (A-1 to A-6) on synthetic streams;
the stage B runner (B0, BR, BM) with W4b-3c's replay machinery; the frozen scoring; the binding (W4b-3c's, with (o)).

## 7. Order, costs and conduct

**Order:** the build → B (the package tests, the network suite, the cases suite, the manifest with the sealed archive) → stage A (written
once, its note committed) → stage B (per lineage in root order: B0, BR, BM) → the readings → the record → Codex's landed review → Arik's
call. **Costs:** B about 3 h; stage A minutes; stage B nine quarter-length replays of about 1–2 min each (BM up to four times longer).
**Allowance:** 1 h for stage B. **Conduct:** as in W4b-3c §7 (every launch gated on AC; tests first; records written once; the source
read only; a continuation after a failure is Arik's call).

## 8. Out of scope

A1 (its flags are head-limited), V8 and V4, any change of default, a deeper refinement limit.

## 9. Limits

- **The slope is a secant estimate** from consecutive evaluations, with the heads and the network moving at the same time.
- **One chunk per lineage.** A converged replay names a candidate (M52 or a larger budget) for a later registration; it does not show that
  A3 runs to its end or passes W4b-3's screen.
- **L1 only**, these constructions, initial states and forcing.

## 10. Deviations

None.

## 11. Amendments before the build (Codex's prereg review, 2026-12-10)

The review: `validation/sanity/W4b-3d_prereg_critical_review__2026-12-10.md` (untracked; sha256 8c4195deea770639...; "Amend before building";
3 P1, 6 P2). Where this section and §0–§10 differ, this section governs. The review computed no registered reading.

### 11-0 What I knew, stated in full (finding 9)

This is a new analysis of an archive W4b-3c already examined. Besides §0: W4b-3c's stage A record (`W4b3c_A.json`) holds, for every
attempt, the terminal-selected capture component, its signed capture trajectory, the fixed head trajectory and the R trajectory. I read
from it, for the seven A3 flagged quarters, **q (the median of the last three ratios R_{i+1} / R_i) 0.43, 0.70, 0.45, 0.92, 0.58, 0.75,
0.59 and 0–1 increases among those ratios**; R is dominated by the capture there. I did not read the capture trajectories, the
per-segment A, R or targets, or any M49 piece. W4b-3c's attempt-2 identity replay of root 102 includes its first quarter (104). The lineage
selection and C1's window come from W4b-3c's outcomes. The predictions below are written with this knowledge.

### 11-1 The gap ratios, not a capture-map derivative (finding 1)

With T_i = max(R_i + c, 0) and e_i = A_i − T_i, M47's update A_{i+1} = T_i gives e_{i+1} / e_i = (T_{i+1} − T_i) / (A_{i+1} − A_i): the
**observed signed gap ratio** of the coupled iteration (the heads, the network and the host move too). It replaces g and G. Per attempt:
E_i = max over segments of |A_i − T_i|; the gap segment's signed ratios and E's ratios over **exactly the three transitions among the last
four evaluations** (fewer than four evaluations, or any |A_{i+1} − A_i| ≤ 1e-12 m³ on the gap segment, or a non-finite input → "not read");
their absolute values, the maximum, and the cumulative change E_last / E_{last−3}; the clipping activity (T = 0) and the gap segment's
changes. **The labels**, in this order: "capture-converged" (the terminal E ≤ 1e-7 m³); "uniform observed decrease" (all three |E ratios| <
1); "mixed or nondecreasing" (otherwise); "not read". No threshold claims convergence within a budget, and no reading is a causal stability
claim. For a scalar λ, ω-relaxation gives 1 − ω + ωλ: at ω = 0.5 it contracts for −3 < λ < 1 and is slower than λ for 0 < λ < 1.

### 11-2 The cap test, per cell and piece (finding 2)

On the terminal evaluation, for each sump cell of the gap segment and each M49 piece (from the evaluation's `m49` block: the cell, the
evaluated `cap_m_d`, the piece's starting pond, request, drain and capture): the piece is **"cap-active"** if its pond rate W / d exceeds the
evaluated cap by more than 1e-12 m/d, **"pond-active"** if W / d is at most the cap, "zero request" if W = 0; the capture against the
scaled requested volume is reported apart ("full acceptance" within 1e-12 m³, or "partial"). **The quarter's label:** "cap-active" if every
piece with a nonzero request is cap-active; "pond-active" if every such piece is pond-active; "mixed" otherwise; "unavailable" if the M49
data are missing. The drywell has no sump cells; its fullness can act on the channels only through the network. The chunk-start
predictor's cap is reported apart where it can be rebuilt from the construction and the attempt's start checkpoint; the labels do not use
it. A label is an association, not the causal dependence of capture on delivery.

### 11-3 The predictions, re-based and frozen (finding 3)

| | prediction | basis | hit | miss | unscored |
|---|---|---|---|---|---|
| P1 | at least 5 of the 7 A3 flagged quarters read "uniform observed decrease" | §11-0's q and increases | 5 or more read so | 3 or more read otherwise | otherwise |
| P2 | at least 5 of the 7 flagged quarters are "cap-active" | the channels near the network's capacity | 5 or more | 3 or more "pond-active" or "mixed" | otherwise |
| P3 | BM succeeds on all three lineages | a decreasing gap reaches the tolerance with more evaluations | all three | any BM flagged or aborted | otherwise |
| P4 | BR does not succeed on any lineage | for 0 < λ < 1, ω = 0.5 slows the decrease | none succeeds, all three read | any BR succeeds | otherwise |

Each prediction is scored apart; a demonstrated counterexample is a miss before any "unscored"; "not read" and "unavailable" are never
counterexamples.

### 11-4 The arms' statuses and the lineage reading (finding 3)

Each arm (B0, BR, BM) ends with one status: **"success"** (exactly one commit, at the prescribed endpoint, unflagged, R ≤ 1); **"flagged"**
(one commit at the endpoint, flagged); **"aborted"** (an evidenced model failure, W4b-3's `classify_failure` as corrected); **"censored"**
(a deadline or the allowance; a commit already in the stream is recovered first, (m)); **"crash"** (any other exception: the stage stops for
Arik's call). Expected model aborts are readings, not failures. **The lineage reading:** "budget" (BM success, BR flagged or aborted),
"relaxation" (BR success, BM flagged or aborted), "either" (both success), "neither" (both flagged or aborted), "partial" (a censored arm
and no reading above). B0 that fails the quarter gate makes the lineage "unread"; BR and BM still run (§11-7).

### 11-5 M52, its executable contract (finding 4)

`feedback["capture_relax"] = ω`, finite, 0 < ω ≤ 1. **Absent or ω = 1 executes the existing assignment A = T exactly** (a separate branch,
not A + 1·(T − A)). Otherwise: the first delivery stays max(P + c, 0); later evaluations deliver A_{i+1} = A_i + ω (T_i − A_i) with T_i the
clipped target; convergence uses the unrelaxed mismatch max |A_i − T_i| ≤ 1e-7 m³ (M47's books); the heads' Aitken update is unchanged; the
committed delivery is the committed evaluation's A, and the carry stays c + R − A (signed, no clipping), with the debt reported apart;
rollback and refinement transactions as M47 (each child recomputes its predictor for its own start and length; a discarded parent does not
advance the carry); M47's refusal of ordinary halving and `hold_rate` stays; M49 unchanged (its coarse cap frozen across pieces, the
ponds refreshed, the checked piece captures aggregated). **Mock tests** (tests first): ω absent and ω = 1 bit for bit with M47 on the pad
and RC chains (every committed series, record and chunk-start state); clipping; the signed carry; a refinement rollback; a piece failure;
a restart from a checkpoint.

### 11-6 The quarter gate and BM (finding 5)

**The frozen table:** root 102: quarter 104, start `c0097.npz`, end `c0098.npz`; root 108: 110, `c0101.npz`, `c0102.npz`; root 114: 116,
`c0105.npz`, `c0106.npz`; restore offset 16. **The quarter gate** (gate I as corrected by (k), (l), for one chunk): the end checkpoint's two
pending queue entries are validated against the lineage's remaining tiling (the first child's second quarter, then the root's second child)
before the source's refinement metadata are excluded; the replay must carry none; exactly two boundaries, one committed chunk, its
evaluations, books, rows, pieces and owned native launches are compared, with the ordinal and name maps and the `n_near` increment.
**BM** runs from the same projected start and one-quarter schedule; its configuration differs only in `max_iter` (8 → 32), asserted; its
first eight evaluations must equal B0's on every physical output and book (their continuation and retention metadata differ at the eighth).
**BR**'s first evaluation must equal B0's (the same delivery). **A dry check of the quarter gate**, registered here: an archive-only
comparison of W4b-3c attempt 2's existing `B0_A3_102` replay (its first committed chunk is quarter 104) against the source, before B; no
native run.

### 11-7 The populations, the replays unconditional, the binding (findings 6, 8)

- **Populations, frozen now by attempt id:** F = the 14 distinct attempts on A3's seven flagged paths; C1 = attempts 99, 100, 101, 107, 113
  (the inclusive window rule); C2 = A2's 20 refined roots and their 68 observed attempts. Each attempt is counted once; the paths are kept
  apart. No outcome filters them; the drywell's fill and convergence are reported, not used to select.
- **G-A** (as corrected by (j)) also validates the segment order (the construction's sids), the 21-segment dimensions, the M49 cell and
  piece coverage and every field the features read; stream updates are applied before the relaxation factors are read.
- **The replays are unconditional:** B0, BR and BM run on all three A3 lineages, whatever stage A reads (§1's "only where the reading
  names" is withdrawn). The order: lineages by root (102, 108, 114); per lineage B0, BR, BM.
- **The binding:** the final registration, the population recipe, the readers and scorers (the source closure), W4b-3b's sealed archive,
  the quarter checkpoints, the constructions, the executable and configuration, and the staged inputs; stage A's record and every gate
  output sealed and verified on consumption (o). **The allowance** (1 h for stage B): each launch's deadline the smaller of 30 min and the
  allowance left, enforced on the process group; failed, killed and repeated launches charged; exhaustion makes the remaining arms
  "censored (allowance)". No unregistered tuning and no native dry check.

### 11-8 The carry-forward, and the A3 supplement (finding 7)

| item | used here for | |
|---|---|---|
| (j) | stage A's validation; "not read" never a counterexample | needed |
| (k), (l) | the quarter gate; the launch outcomes validated | needed |
| (m) | a committed quarter recovered from an interrupted stream | needed |
| (n) | identifier validation (the A0 projection part is maintenance) | maintenance |
| (o) | sealed stage A and gate outputs, verified on use | needed |

**A-6 becomes the "A3 supplement"** (A1 stays out of scope): per evaluation of F, the state inventory (V and V_max per segment, the
ponds at the gap segment's cells, `full_seg`, `network_full`, the drywell's fill), the fixed-component head and capture trajectories, the
switching inventory (the lumped contact and `contact_dry`, `wet_frac` or U crossing 0, the drywell's head mask and its complement, the
water-limited branch), the family and component changes; the host censuses of C1 and C2; the discarded attempts' work (their launches
and M40's refine columns). W4b-3c's records are kept as they are.

## 12. Amendments before the build (Codex's second prereg review, 2026-12-11)

The review: `validation/sanity/W4b-3d_prereg_critical_review2__2026-12-10.md` (untracked; sha256 787a34e2ea266455...; "Amend again before
building"; 3 P1, 3 P2; of the first review's 9 findings, 1 resolved and 8 partly). Where this section and §11 or the text above differ, this
section governs. The review computed no registered reading.

### 12-0 What the predictions can show

P1 is a secondary archive check informed by §11-0's summaries of the same tails; it is not independent predictive confirmation. P2 tests
the newly defined piece activity. P3 and P4 are falsifiable intervention forecasts; their scalar-λ reasoning is a heuristic (positive E
ratios do not establish a positive eigenvalue of the coupled iteration, a convergence within 32 evaluations, or a slower relaxed iteration).

### 12-1 The cap test's decision table (finding 1)

Over the **cell–piece pairs** of the gap segment's sump cells on the terminal evaluation, from `m49`: the cell, `cap_m_d` (cap), `scale`,
and per piece `d`, `W_start_m` (W), `request_m_d`, `drain_m_d`, `capture_m3`; the cell area from the bound construction.

| pair | condition (in this order) |
|---|---|
| invalid | a field missing or non-finite, or d ≤ 0 |
| no demand | W ≤ 0 |
| cap-blocked | W > 0 and cap ≤ 0 |
| cap-active | W / d > cap · (1 + 1e-12) |
| pond-active | W / d < cap · (1 − 1e-12) |
| tie | otherwise (within the band) |

**Acceptance** per pair with W > 0: the comparator is `drain_m_d × d × area`; "no scaled demand" if it is 0 (a zero policy scale shows
here); "full acceptance" if |capture − comparator| ≤ 1e-12 m³ + 1e-9 · comparator; "shortfall" or "excess" beyond that band. Reported, not
used by the label. **The quarter's label:** "unavailable" if any pair is invalid or the segment has no sump cells; "no demand" if no pair
has W > 0; "cap-active" if every pair with W > 0 is cap-active or cap-blocked; "pond-active" if every such pair is pond-active; "mixed"
otherwise (ties included). **P2:** hit when 5 or more quarters read "cap-active"; miss when 3 or more read "pond-active", "mixed" or "no
demand"; otherwise unscored ("unavailable" is never a counterexample).

### 12-2 The gap label's precedence (finding 2)

After G-A: (1) a valid terminal E ≤ 1e-7 m³ reads **"capture-converged"**, whatever the number of evaluations; (2) otherwise, with at
least four evaluations and E_{last−3}, E_{last−2}, E_{last−1} finite and positive and the three ratios finite: **"uniform observed
decrease"** if all three E ratios are below 1, **"mixed or nondecreasing"** otherwise; (3) otherwise **"not read"**. The fixed
terminal-selected component's signed ratios are guarded apart (|A_{i+1} − A_i| > 1e-12 m³ on that segment, finite values) and marked
"unavailable" where the guard fails; they never suppress the E label. Both the fixed component and the per-evaluation maximiser of E are
reported.

### 12-3 Validity before scoring; the statuses completed (finding 3)

Each arm records its **execution outcome** and, apart, its **evidence validity**. Outcomes: "success" (exactly one commit, its end within
1e-9 d of the prescribed endpoint, unflagged, and R_combined = max(r, E / 1e-7 m³) ≤ 1 on its retained evaluation); "flagged" (one commit at
the endpoint, flagged, R_combined > 1); "aborted" (an evidenced model failure; a commit or decisive abort evidence in the stream is
recovered first); "censored" (a deadline or the allowance); "unrun (stage stopped)"; "invalid completion" (a normal return with a wrong
commit count or endpoint, or inconsistent flag and R_combined: a validation crash, the stage stops for Arik's call); "crash". Validity: B0
passes the quarter gate; BM passes its prefix identity with B0 (§12-4); BR passes its first-evaluation identity with B0. **An arm counts for
P3 or P4 only when B0 and its own identity check passed**; otherwise it is kept as a diagnostic and is never a counterexample. **P3:** hit
when all three BM arms are valid successes; miss on any valid BM "flagged" or "aborted"; otherwise unscored. **P4:** miss on any valid BR
success; hit when all three BR arms are valid and none succeeds; otherwise unscored. A valid demonstrated counterexample defeats censoring
elsewhere.

### 12-4 BM's prefix schema; BR's first evaluation; M52's tests (finding 4)

**BM against B0, evaluations 1–8:** the incoming head relaxation (`omega_in`), every evaluated input and output state, the M47 and M49
blocks, and each evaluation's own host evidence (its rows taken from both the host's booked and rejected inventories, owned by the
evaluation through §11-8's join) are equal; the outgoing weight (`omega_out`) is equal through evaluation 7; at evaluation 8, B0's record
has `omega_out` null and is retained (the limit), and BM's has a finite `omega_out` and is not retained -- validated as the expected
difference. **BR against B0, evaluation 1:** every evaluated state, both blocks, the host evidence and the outgoing head update are equal
(M52 changes the delivery only from evaluation 2); later head trajectories may differ ("unchanged Aitken" means the algorithm).
**M52's mock tests** compare against the pinned legacy implementation (ω absent) on discarded as well as committed evaluations, name the
provenance-only exemptions (the log header), and exercise the relaxation, the rollback, a piece failure and a restart at ω = 0.5 as well
as the legacy branches.

### 12-5 The dry check's view and binding (finding 5)

The registered dry check reads a **first-quarter view** of W4b-3c attempt 2's `B0_A3_102`: replay chunk 0 (8 evaluations), checkpoints
`c0001` and `c0002`, the series and books aligned to that chunk, and its 16 owned launches. It first validates the containing replay
(W4b-3c's gate I record for it passed) and the ownership of the 16 launches, then excludes the later suffix. The quarter-end queue is
validated by the recursive base-unit split. Fresh B0 runs keep the exact-one-quarter requirement. **Before the dry check**, its inputs
(W4b-3c attempt 2's records and the `B0_A3_102` replay inventory, the parent registrations, records and reviews it reads, and the view's
recipe) are sealed; its output is sealed, and B verifies both.

### 12-6 The A3 supplement's sources (finding 6)

| quantity | source | time | unit | unavailable when |
|---|---|---|---|---|
| segment volume | `wl.books.V_end` | evaluation end | m³ | missing |
| segment V_max | the bound construction (`net.V_max()`) | fixed | m³ | — |
| fill | V_end / V_max | evaluation end | 1 | either missing |
| ponds | `m49` pieces' `W_start_m` per cell | piece start (no end ponds) | m | no M49 block |
| fullness | `full_seg`, `network_full` | evaluation output | flag | missing |
| contact switch | `contact`, `contact_dry` between consecutive evaluations | input / trial | label | missing |
| wet switch | `wet_frac` changing between 0 and > 0 | evaluation | 1 | missing |
| U switch | `u_sum` changing sign | evaluation | m³ | missing |
| drywell masks | `wl.slices[20].head` and its complement over the full slice dimension | evaluation | flags | missing |
| branch | `wl.branch` | evaluation | label | missing |
| head trajectory | `resid_raw_m` at the terminal head limiter's `names` index | evaluation | m | not in `names` |
| capture trajectory | the terminal gap segment's `delivered_m3 − target_m3` | evaluation | m³ | missing |

The wet and U switches are both reported, never merged. Native work is reported per discarded attempt where the launch join owns it;
M40's refinement work only at its committed-chunk aggregate (the source records no per-attempt M40 counters), never split among
ancestors. The matrix's (n) row: identifier validation is needed here; the A0 projection's maintenance is separate.

## 13. Build readings (2026-12-11, before the dry check and B)

The build ran on Arik's "Build now" (2026-12-11), tests first, except where stated.

- **The carry-forward (j)–(o):** tests `6a7da95`; W4b-3c fixture corrections forced by the stricter contracts `9660217` (T14's series
  fixture holds every registered series; `_launch3`'s decks carry their stop time) and `e29113b` (e3's and T19b's failed launches carry
  their failure evidence); code `97f8fc2`. A read-only check: the stricter gate I and G-A pass on W4b-3c attempt 2's three B0 replays.
- **M52** (`coupler.py`): tests `5039a40` and `d003c03`, code `d9d1e40`. **One test correction after the code:** M52-2b's precondition
  required every segment's target to be positive at a debt of −0.002 m³; two segments capture nothing (R = 0). The precondition now
  covers the capturing segments only; the relaxed-recurrence assertions before it passed. **The clipping test needed a resumed debt:** the
  legacy RC chain has no clipped evaluation (29 evaluations, none with R + c < 0), so M52-2b resumes its chunk 1 with a debt on every
  segment. The M47-family suites pass with M52 (417 tests).
- **This driver** (`parflow/cases/w4b3d.py`): tests `9500eb7`, code `fa3d192`. **One test correction after the code:** D1e's tie was not a
  tie in floating point (0.010001 − 0.01 ≠ 0.020001 − 0.02); it now uses exact binary gaps. Two draft-test defects were corrected before
  the tests were committed (a base gap whose terminal value fell under 1e-7 m³; a family test whose head value did not dominate).
- **An aborted arm cannot be valid.** `run_coupled` writes `coupled.npz` only when the run returns, so an aborted BR or BM has no host
  rows and fails its identity check (§12-4 requires the rows from both inventories). Such an arm is a diagnostic and never scores: P3's
  "a valid BM aborted" miss clause and P4's "aborted" hit clause cannot be met by an aborted arm. A censored arm whose commit is recovered
  from its stream has the same limit. The contract is unchanged; this states what it can show.
- **The predictor's cap** (§11-2, reported apart where rebuilt) is not rebuilt in this build; stage A's record says so. The labels do not
  use it.
- **C1's recipe** (A3's committed unrefined depth-0 attempts starting in [0.29, 0.3148] d) reproduces the frozen ids; the driver checks the
  recipe against the frozen F, C1 and C2 counts and reads nothing when they differ.
- **Build checks on the archive, no value printed:** `read_archive` (stage A's computation) runs on the archive and serializes. I printed
  only its key names and its structural gates: the populations reproduce the frozen ids; the streams' segment order is the
  constructions'; G-A passes on all 8 A3 groups (3 lineages, 5 C1 attempts) and all 20 A2 lineages; the launch joins own every launch.
  No label, ratio, cap pair or prediction was printed or read. On W4b-3c attempt 2's `B0_A3_102`, the first-evaluation identity and the
  host evidence of its first eight evaluations pass against themselves (2 launches and 1 row each, from the booked and rejected
  inventories).
- **The archive's structure on the test suite (no registered reading):** the frozen populations, the quarter table (each quarter the
  lineage's first committed flagged attempt, at the root's start, restore offset 16, its end checkpoint present), the segment order, the
  M49 coverage of the sump cells, the dry view's shape (8 evaluations, 1 commit, 16 owned launches, checkpoints `c0001`, `c0002`).
- **My exposure while building** (in addition to §11-0): while I inspected the `m49_pieces` structure I printed the first M49 entry of
  W4b-3c attempt 2's `B0_A3_102` (quarter 104's retained evaluation): the first seven cells' `cap_m_d` 2.99–5.42 m/d, piece 0's d
  0.000371 d, the first four cells' `W_start_m` 0.0024–0.0055 m. I did not identify the gap segment's cells or compute any label. P2's
  reading uses the terminal evaluation of each flagged quarter in the source archive; quarter 104's terminal evaluation is the one
  printed, since the replay reproduced it.
- **Static audits** of `w4b3d.py`: every attribute it uses on the imported modules exists; ruff finds no undefined name.
- **The order from here:** the dry check (stage D) writes into `~/parflow-runs/w4b3d/`; its sealed inputs include this driver, so a later
  driver change requires a fresh archive. Then B, stage A, its note, stage B, R.

## 14. Deviations after the build

### 14-1 B failed on my launch error; a guard and a fresh attempt (2026-12-11, Arik's call)

**What happened.** Attempt 1 (`~/parflow-runs/w4b3d/`): the dry check passed (15:22); B ran 15:22–18:08 on AC. The package tests (94),
the network suite (1,836 passed, 5 skipped) and the cases suite (207) returned 0, the source closure stayed frozen and the dry check
verified, but the manifest failed: "the executable's libraries are not all hashed" (`exe_libs`: "no executable at bin/parflow"). **My
error:** I launched B without `PARFLOW_DIR=~/parflow/install`, which every native launch needs. The same omission skipped three native
ParFlow tests (`test_parflow_host` ×2, `test_w4b_extensions` ×1; W4b-3c's B had only the two registered skips). B's gate caught it; B's
record stays as written (`all_pass` false) and attempt 1 ends there. No stage A, note or replay ran.

**Arik's call (2026-12-11): "Guard + fresh attempt".** (1) A guard, tests first: B refuses before the suites when the executable or its
linked libraries are not all found and hashed (the manifest's own executable check, moved to B's start); nothing is saved. (2) Attempt 2
in a fresh archive, `~/parflow-runs/w4b3d_a2/`: the dry check again (its sealed inputs include the changed driver), then B with
`PARFLOW_DIR` set, then the rest of §7's order unchanged. Nothing registered changes: the readings, the gates, the predictions and the
scoring are §11 and §12's.
