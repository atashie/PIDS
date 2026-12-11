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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the build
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
