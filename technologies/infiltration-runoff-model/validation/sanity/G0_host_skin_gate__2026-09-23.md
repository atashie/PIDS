# G0 — host surface-partition gate at scale — RECORD (2026-09-23; stage 1 complete incl. the full clay ladder, stage 2 running)

**Pre-registration:** `docs/plans/2026-09-23-G0-host-skin-gate-prereg.md` (§7 logs four deviations, all
before the affected rungs were evaluated). **Machine:** this Mac, native ParFlow v3.15.0, 10 cores, two
to three runs concurrently (wall-clock per run below is under that load). **Driver / evaluator:**
`parflow/cases/run_g0_local.py`, `g0_report.py` (+ the per-interval loss diagnostic added during the
gate, `7604781`). **Summaries:** `~/parflow-runs/g0/summaries/` (set-aside realizations prefixed
`STALLED_ss5_`, `STALLED_ss20_`, `SS20_`, `STALLED_ss80_`). **Codex adversarial review:** still owed.

## 1. Verdict (stage 1, DX = 1 m)

| Cell | Package A (graded skin 18 / 6 / 2 mm) | Verdict |
|---|---|---|
| loam, 300 mm reference storm | f = 0.362 → 0.386 → 0.394 (edge meter); 0.353 → 0.376 → 0.384 (identity); increments 2.4 then 0.8 pp on both meters; books 0.9–1.0 %; no stall at ss5 | **PASS** |
| sand, intense storm | f = 0 at every rung (books 1.0–1.2 %) | **PASS as a null** (no spurious runoff; the cell cannot run off by construction, prereg §7.1) |
| dry clay, 300 mm | no clean three-rung sequence at any lever: A2 (6 mm) stalls at ss5, ss20, ss80, SMG and the Walker2 forcing (five levers); A3 (2 mm) completes only at ss80 (books 2.0 %); A1 completes at ss20/ss80 (books 1.9–2.0 %); runoff rises with refinement, B 0.522 → A1 0.583 → A3 0.626 (+10 pp) | **FAIL package A**; package B not judgeable without its closure (§4) |

Runtime: every 1 m run finished in 2–14 min per 0.9 simulated days (prereg bar: 1 h per storm-day),
so the stop rule never triggered. Loam: 1.8–2.1 min per rung; sand: 9–11 s.

## 2. Stage-1 evidence, every realization

Loam and sand (ss5, PFMG):

| cell | rung | frames | f_edge | f_ident | books % | loss % | wall-clock |
|---|---|---|---|---|---|---|---|
| loam | A1 | 41 | 0.3622 | 0.3530 | 0.92 | 0.05 | 2.1 min |
| loam | A2 | 41 | 0.3860 | 0.3759 | 1.01 | 0.07 | 1.9 min |
| loam | A3 | 41 | 0.3936 | 0.3840 | 0.96 | 0.08 | 1.8 min |
| sand | A1/A2/A3 | 41 | 0.0000 | −0.010…−0.012 | 1.0–1.2 | 0.04 | 9–11 s |

Dry clay, the full ladder (frames of 41; "loss" = largest single-interval water loss with no meter,
as a fraction of rain):

| rung | lever | frames | stalled | f_edge | f_ident | books % | loss % | wall-clock |
|---|---|---|---|---|---|---|---|---|
| A1 | ss5 | 39 | yes | 0.548 | 0.593 | 4.5 | — | 6.4 min |
| A1 | ss20 | 41 | no | 0.5825 | 0.5631 | 1.94 | 0.22 | 10.3 min |
| A1 | ss20 + SMG | 33 | yes | 0.442 | 0.685 | 24.3 | 25.5 | 5.8 min |
| A1 | ss80 | 41 | no | 0.5830 | 0.5631 | 2.00 | 0.18 | 11.2 min |
| A2 | ss5 | 19 | yes | 0.598 | 0.585 | 1.4 | — | 6.4 min |
| A2 | ss20 | 39 | yes | 0.583 | 0.625 | 4.2 | — | 7.2 min |
| A2 | ss20 + SMG | 21 | yes | 0.609 | 0.595 | 1.4 | — | 14.2 min |
| A2 | ss80 | 39 | yes | 0.583 | 0.625 | 4.2 | 5.9 | 6.1 min |
| A2 | ss80 + Walker2 forcing | 30 | yes | 0.424 | 0.763 | 33.9 | 35.4 | 3.4 min |
| A3 | ss5 | 31 | yes | 0.451 | 0.759 | 30.8 | — | 3.6 min |
| A3 | ss20 | 41 | no (all frames) | 0.6267 | 0.7587 | 13.2 | **14.8** | 8.5 min |
| A3 | ss20 + SMG | 38 | yes | 0.574 | 0.652 | 7.7 | 9.1 | 12.2 min |
| A3 | ss80 | 41 | no | 0.6263 | 0.6062 | 2.01 | 0.21 | 7.2 min |
| B (50 mm) | ss20 | 41 | no | 0.5221 | 0.4994 | 2.27 | 0.09 | 7.2 min |

## 3. What the clay ladder taught

1. **A diverged solve can dump every frame.** The A3 ss20 realization has all 41 frames and would have
   passed the record's stall detector (frame count / phase boundaries). Its books are 13 % because
   47 m³ (15 % of the rain) vanished from the wetting-front layers (dz 77–173 mm, S 0.93 → 0.65 and
   0.70 → 0.42) in the first interval after rain-off, with no outflow; ParFlow's recession log shows
   three accepted steps. The tripwire that caught it is the water-content books; the per-interval
   loss diagnostic (`g0_report.py`, "loss %") now flags it directly and belongs in every future
   evaluator.
2. **The lever ladder is not answer-invariant on this domain.** SMG (the records' answer-invariant
   rescue on the 3 × 4 m boxes) made every clay rung worse (stalls, 9–25 % losses). The time lever
   (ss20 → ss80) rescued A1 and A3 but not A2, which stalls mid-storm at every lever tried (five: ss5,
   ss20, ss80, SMG, ss80 + Walker2 forcing).
3. **ParFlow's books on dry clay under 300 mm close to ~2 %, not 1 %.** Even the clean A1/A3/B
   realizations carry a 1.9–2.3 % storm-phase drift between the edge meter and the identity (loam:
   0.9–1.0 %). ParFlow's own `overlandsum` agrees with the Manning edge meter to 0.3 %, so the drift
   is in the subsurface solve. The prereg's 1 % books criterion (§4.4) is therefore not met by any clay
   rung; the admission relaxation to 1.5 % (§7.3) does not rescue them either.
4. **Dry clay IS skin-sensitive, in the opposite sense to the shallow-water-table record.** Runoff
   rises with refinement: 50 mm top 0.52 → 18 mm 0.58 → 2 mm 0.63 (edge meter; identity 0.50 → 0.56
   → 0.61). The thin skin resolves the early sorptive intake into the wilting-point clay, which the
   coarse top cell over-admits. The partition record's "clay −3.7 pp" (§26) was a storage-limited
   shallow-WT box; the dry column is sorptivity-limited, as the prereg §5 anticipated. Whether A3 is
   converged cannot be said: A2 is missing and A1→A3 is +4.3 pp.
5. **Loam refines the other way and converges**: 0.362 → 0.386 → 0.394 (+2.4, +0.8 pp), i.e. the
   coarse skin UNDER-predicts runoff here, opposite to the in-house FEM finding on the unit cell
   (0.547 → 0.312). Not a contradiction of physics, a difference of construction (dry 3 m column vs a
   1 m column with a water table); recorded, not interpreted further.

## 4. Consequence for the plan (prereg §6; proposal for Arik's decision)

- Loam PASSES package A at 1 m: the graded 2 mm skin (A3, or A2 at ≤ 1 pp) is a usable host skin
  for loam-class soils. Stage 2 (DX = 0.25 m) is running for loam and sand.
- Dry clay FAILS package A: no converged three-rung sequence exists at any registered lever and the
  books never close within the criterion. Package B (coarse 50 mm top) runs cleanly (books 2.3 %) but
  is the unconverged coarse end of a 10 pp sequence, so by §4 it can only pass together with the
  registered surface-skin closure — which was never built. The prereg's "FAIL on both → host
  decision reopens" is therefore NOT yet triggered: B has not been evaluated with its closure.
- **Proposal:** build the registered closure as "fine 1-D columns feeding the top cell" using the W2
  engine in vertical planar mode (the same Richards solver that reproduced the resolved references to
  ≤ 1 %, with gravity on): per host column, a 2 mm-resolved 1-D column takes the rain, returns the
  infiltration flux to the host's 50 mm top cell as its top BC and the excess as ponding; the host
  keeps redistribution, lateral flow and routing. Gate it (a) on 1-D column convergence (the same
  three-rung criterion, in the column solver, where refinement is free), (b) against the ParFlow
  loam A3 partition at 1 m (must agree within 1 pp on a cell that ParFlow can converge), then
  (c) rerun the clay G0 cell with B + closure. If (c) still fails the books, the host decision reopens
  as registered.

## 5. Stage 2 (DX = 0.25 m; loam A2/A3, sand A3)

Running at the time of writing (started 15:35). Runtime is already a finding: the 0.25 m loam rungs
(104 × 160 × 24 = 400 k cells, ss5) had completed 3 of 41 dumps after 50 min, i.e. roughly 10 h per
0.9 simulated days on this machine versus 2 min at 1 m — a ~300× cost for a 16× cell count. Dense mode
(DX ≈ trench width, plan §3.1) at acre scale is therefore not a workstation job with this host as
configured; results are appended when the runs finish.
