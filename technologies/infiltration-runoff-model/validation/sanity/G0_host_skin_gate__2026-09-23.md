# G0 — host surface-partition gate at scale — RECORD (2026-09-23/25; stages 1 and 2 COMPLETE on the corrected construction; PASS on the reconciled criteria (prereg §7.17), scoped to the kinematic featureless partition; Codex review integrated in §8; **GATE CLOSED: PASS, Arik 2026-09-25**)

**Pre-registration:** `docs/plans/2026-09-23-G0-host-skin-gate-prereg.md` (§7 logs 18 deviations; 5–9 come
from the adversarial review `W0_G0_adversarial_review__2026-09-23.md`, 10–13 were logged after the
corrected rerun and before the affected rungs were evaluated). **Machine:** this Mac, native ParFlow
v3.15.0, 10 cores; runs were 2–6 at a time and the wall-clock column states the load. **Driver /
evaluator:** `parflow/cases/run_g0_local.py`, `g0_report.py` (`overlandsum` runoff meter, identity meter,
books tripwire, signed per-interval loss, phase stamps). **Summaries:** `~/parflow-runs/g0/summaries/`
(corrected realizations carry `_nogw` in the tag; pre-correction summaries are VOID, appendix A).
**Codex adversarial review:** landed 2026-09-25 (handoff §10: nine findings, all upheld); integrated in §8.

This version REPLACES the stage-1 record written before the review. Every number below comes from the
corrected construction: outlet face closed (`PF_NOGW=1`, all faces no-flow), each realization in a
fresh run directory, the deck reading only its own dumps and stamping each phase's reached time.

## 1. Verdict (stage 1, DX = 1 m; registered criteria §4 with the §7.1 null rule and the §7.12 A4 extension)

| Cell | Runoff fraction f at t_end, edge meter (`overlandsum`) | Increments (pp) | Books | Verdict |
|---|---|---|---|---|
| loam_ref (loam, 300 mm / 0.6 d) | A1 0.3627 → A2 0.3854 → A3 0.3931 | 2.27, 0.77 | 0.00 % | **PASS** on A1–A3 (both meters) |
| sand_int (sand, 150 mm / 0.15 d) | 0.0000 at A1/A2/A3 | 0, 0 | 0.01–0.02 % | **PASS as a null** (no spurious runoff; cannot run off by construction, §7.8) |
| loam_int (loam, 150 mm / 0.15 d; added by §7.8) | A1 0.4561 → A2 0.5098 → A3 0.5295 → A4 0.5346 | 5.37, 1.97, 0.51 | 0.00 % | **PASS** on A2–A4 (§7.12); on A1–A3 alone it misses criterion 3 by 0.97 pp |
| clay_ref (clay, 300 mm / 0.6 d, dry) | A1 0.5822 → A2 0.6140 → A3 0.6257 → A4 0.6286 | 3.18, 1.17, 0.29 | 0.00–0.04 % | **PASS** on A2–A4 (§7.12); on A1–A3 alone it misses criterion 3 by 0.17 pp |

Identity meter (rain − ΔW_soil − ΔPond)/rain gives the same verdicts: loam 2.27/0.77 pp; loam_int
1.97/0.51 pp on A2–A4; clay 3.19/1.21/0.27 pp. Both meters agree to ≤ 0.04 % of rain on every counted
rung (§3). The §7.12 extension was committed at 16:33:37 −04:00 (`85282ec`; the prereg's prose stamp "16:40"
is approximate) on the loam_int result; the clay A2 summary it is now applied to was written at 16:53:45
(order confirmed from the commit and file times by Codex, G0-S2-09).

**Stage 1 PASSES in all four cells at DX = 1 m, and stage 2 PASSES in all four at DX = 0.25 m (§5).**
By prereg §4 as reconciled in §7.17 that is G0 PASS — an explicit amendment (the stage-2 two-rung set and
the null control are not literal §4), scoped to the kinematic `OverlandFlow` partition on this closed,
featureless hillslope (§8; Codex G0-S2-02/07). The Codex review landed 2026-09-25 (§8). **Arik called the gate on 2026-09-25: PASS**, with this scope; host skin A3 at either DX; routing option A (plan rev. 3.1) means the result transfers to the host without a new run.

Runtime bar (§4.5, 1 h per storm-day, read per §7.17 as event hours / storm days: 22 min per 0.6 d storm =
37 min per storm-day): the slowest counted 1 m realization is clay A2 at 22 min per event for
0.9 simulated days under four concurrent runs plus a 4-rank MPI job; the same rung class runs in 4 min
with two concurrent runs (§2). The stop rule never triggered.

## 2. Every realization on the corrected construction (provenance table)

Grid 26 × 40 × 24 (1040 m², H = 3 m), ψ_ic = −150 m, PFMG unless stated, `ResidualTol` 1e-6 unless
stated. frames = dumps of 41; phases = storm reached / recession reached (of 0.6 d and 0.3 d);
f_edge = `overlandsum`/rain at t_end; f_ident = identity; books = |f_edge − f_ident|; loss = largest
single-interval unmetered volume, signed (+ = vanished, − = appeared), as a fraction of rain;
f@storm = f_edge at rain-off; f_man = the Manning edge reconstruction (cross-check only, §7.10);
wall-clock = the deck's `WALLCLOCK_SECONDS` with the number of concurrent runs in brackets.
"Counted" = admitted by the evaluator (not stalled, books ≤ 1 %, meter present) and selected by the rule frozen
in prereg §7.17: the fewest non-default levers, then the lowest books. (Until 2026-09-25 the code's rule was
"lowest books", which would have counted the SMG/PFMG clay A2 duplicate below — books 0.0323 vs 0.0325 %, a
0.0004 pp difference, Codex G0-S2-09; the labels in this table were always the registered-default realization.)

| cell | rung | lever | frames | phases | f_edge | f_ident | books % | loss % | f@storm | f_man | wall-clock | counted |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| loam_ref | A1 | ss5 | 41 | 0.6 / 0.3 | 0.3627 | 0.3628 | 0.00 | −0.00 | 0.3619 | 0.3651 | 137 s [6] | yes |
| loam_ref | A2 | ss5 | 41 | 0.6 / 0.3 | 0.3854 | 0.3855 | 0.00 | 0.00 | 0.3845 | 0.3882 | 122 s [6] | yes |
| loam_ref | A3 | ss5 | 41 | 0.6 / 0.3 | 0.3931 | 0.3931 | 0.00 | −0.00 | 0.3922 | 0.3963 | 121 s [6] | yes |
| sand_int | A1 | ss5 | 41 | 0.15 / 0.3 | 0.0000 | −0.0002 | 0.02 | −0.00 | 0.0000 | 0.0000 | 9.3 s [6] | yes |
| sand_int | A2 | ss5 | 41 | 0.15 / 0.3 | 0.0000 | −0.0001 | 0.01 | −0.00 | 0.0000 | 0.0000 | 9.4 s [6] | yes |
| sand_int | A3 | ss5 | 41 | 0.15 / 0.3 | 0.0000 | −0.0001 | 0.01 | −0.00 | 0.0000 | 0.0000 | 9.6 s [6] | yes |
| loam_int | A1 | ss5 | 41 | 0.15 / 0.3 | 0.4561 | 0.4561 | 0.00 | −0.00 | 0.4507 | 0.4773 | 52 s [6] | yes |
| loam_int | A2 | ss5 | 41 | 0.15 / 0.3 | 0.5098 | 0.5098 | 0.00 | −0.00 | 0.5042 | 0.5323 | 51 s [6] | yes |
| loam_int | A3 | ss5 | 41 | 0.15 / 0.3 | 0.5295 | 0.5295 | 0.00 | −0.00 | 0.5238 | 0.5519 | 62 s [6] | yes |
| loam_int | A4 | ss5 | 41 | 0.15 / 0.3 | 0.5346 | 0.5346 | 0.00 | −0.00 | 0.5290 | 0.5573 | 960 s [4 + MPI] | yes |
| clay_ref | A1 | ss20 | 39 | **0.566** / 0.3 | 0.5122 | 0.6123 | 10.01 | +10.00 | 0.5122 | 0.5486 | 345 s [6] | no — storm stalled |
| clay_ref | A1 | ss20, tol 1e-5 | 41 | 0.6 / 0.3 | 0.5822 | 0.5818 | 0.04 | −0.01 | 0.5799 | 0.5835 | 1264 s [4 + MPI] | yes |
| clay_ref | A2 | ss20, SMG storm + PFMG recession | 35 | **0.427** / 0.3 | 0.4043 | 0.7044 | 30.01 | +30.00 | 0.4043 | 0.5130 | 374 s [6] | no — storm stalled |
| clay_ref | A2 | ss20, tol 1e-5 | 41 | 0.6 / 0.3 | 0.6140 | 0.6137 | 0.03 | −0.01 | 0.6117 | 0.6182 | 1347 s [4 + MPI] | yes |
| clay_ref | A2 | ss20, tol 1e-5, SMG storm + PFMG recession | 41 | 0.6 / 0.3 | 0.6140 | 0.6137 | 0.03 | −0.01 | 0.6117 | 0.6182 | 1390 s [4 + MPI] | duplicate (lever check: −0.0004 pp) |
| clay_ref | A3 | ss20 | 41 | 0.6 / 0.3 | 0.6257 | 0.6258 | 0.00 | 0.00 | 0.6233 | 0.6272 | 449 s [6] | yes |
| clay_ref | A3 | ss20, tol 1e-5 | 21 | 0.6 / **0.0027** | 0.6234 | 0.6234 | 0.01 | −0.00 | 0.6234 | 0.6185 | 198 s [2] | no — recession stalled (storm end +0.003 pp vs the counted A3) |
| clay_ref | A4 | ss20, tol 1e-5 | 41 | 0.6 / 0.3 | 0.6286 | 0.6284 | 0.02 | −0.00 | 0.6263 | 0.6304 | 232 s [2] | yes |

Lever invariance on this construction, where two completed realizations of one rung exist: clay A2
SMG-storm vs PFMG at tol 1e-5, −0.0004 pp at t_end and +0.0012 pp at rain-off; clay A3 tol 1e-5 vs
tol 1e-6 at rain-off, +0.003 pp. The clay ladder therefore mixes tolerance rungs (A1/A2/A4 at 1e-5,
A3 at 1e-6) with a demonstrated lever effect three orders below the criterion. The MPI 2 × 2 probe
of loam A3 (separate directory `~/parflow-runs/g0_mpi`) gave f_edge 0.39309 vs the serial 0.39310.

Set-asides: the three stalled clay realizations above are the only non-counted runs on the corrected
construction. Nothing was re-run in place; every tag has one directory. Count at 1 m: 18 realizations (14
counted, 3 stalled, 1 duplicate); the plan's §12 row said 17 (corrected 2026-09-25, Codex G0-S2-09).

## 3. The clay ladder at rain-off and at t_end

| rung (top cell) | f@storm (rain-off, 0.6 d) | f at t_end (0.9 d) | Δ t_end − storm (pp) |
|---|---|---|---|
| A1 (18 mm) | 0.5799 | 0.5822 | +0.23 |
| A2 (6 mm) | 0.6117 | 0.6140 | +0.23 |
| A3 (2 mm) | 0.6233 (tol 1e-6); 0.6234 (tol 1e-5) | 0.6257 | +0.24 |
| A4 (1 mm) | 0.6263 | 0.6286 | +0.23 |

Increments at rain-off 3.18, 1.16, 0.30 pp; at t_end 3.18, 1.17, 0.29 pp. The recession adds a
uniform +0.23 pp (the pond draining after rain-off) and moves no increment: the partition is set
during the storm, and the review's storm-end ladder (G0-3) and the registered t_end read agree.

Meters on the counted rungs: `overlandsum` and the identity agree to 0.00–0.04 % of rain in every
cell; the Manning reconstruction over-counts by +0.15 to +0.20 pp on clay, +0.32 pp on loam and
+2.1 to +2.3 pp on loam_int (19 mm ponds), the reason for §7.10.

## 4. Registered predictions (prereg §5) versus outcomes

| Item | Registered prediction | Outcome | Score |
|---|---|---|---|
| clay_ref | f decreases with refinement; \|A3 − A2\| < 1 pp; total shift a few pp | f RISES with refinement, +4.6 pp A1 → A4; \|A3 − A2\| = 1.17 pp; \|A4 − A3\| = 0.29 pp | direction wrong; magnitude right; convergence one rung later than predicted |
| loam_ref | most mesh-sensitive cell; A1 over-predicts by > 5 pp; A2–A3 within 1–2 pp; likeliest FAIL | A1 UNDER-predicts by 3.0 pp; A2–A3 0.77 pp; PASS; not the most sensitive cell | direction wrong; magnitude smaller; the FAIL call wrong |
| sand_int | A1 over-predicts by ~5 pp; converges by A3 | zero runoff at every rung | not testable: the cell was mis-specified (§7.8); kept as the null |
| loam_int | (none — added after the review) | 0.4561 → 0.5346, +7.9 pp A1 → A4; the most mesh-sensitive cell | unregistered; recorded as a finding |
| Solver | A3 needs ss20 or SMG in ≥ 1 cell; A1 clean at ss5 | loam, sand, loam_int clean at ss5 on every rung incl. A4; clay needs ss20 AND tol 1e-5 at A1/A2/A4 and completes A3 at ss20 / tol 1e-6 only; SMG neutral at tol 1e-5 and no rescue at 1e-6 | half right: the ladder is needed, but only in clay, and the working lever is tolerance, not preconditioner |
| Runtime | unknown; the point of the gate | 1 m: seconds (sand) to 4–8 min (clay) per 0.9 d at ≤ 6 concurrent runs; up to 22 min under 4 runs + MPI; bar 1 h per storm-day never approached. 0.25 m: 33 s (sand) to 10.5 h (clay A2) per 0.9 d on 2 × 2 ranks (§5) | measured |
| DX effect | < 2 pp between 1 m and 0.25 m at converged A3 | clay +0.10 / +0.06, loam +0.11 / −0.07, loam_int +0.22 / +0.09 pp (edge / identity) at A3; all rungs within ±0.25 pp | right, by an order of magnitude |

## 5. Stage 2 (DX = 0.25 m; 104 × 160 × 24 = 399 k cells)

Registered set (prereg §2 + §7.8): clay_ref, loam_ref, loam_int × A2/A3 and sand_int × A3 (7 runs);
the §7.12 A4 extension applies per cell if its A3 increment exceeds 1 pp. The pre-correction launch
(15:34, loam A2/A3, open face, two jobs beside three to four clay runs) was killed after the review; it
had reached 3 of 41 dumps in 50 min, i.e. an extrapolated ~10 h per run — a loaded, pre-correction
number that is not carried forward. The relaunch on the corrected construction measures the cost
afresh; results and the DX-effect row of §4 are appended when the runs finish.

MPI topology (§7.13): answer-invariant on the partition — three realizations of the 1 m loam A3 rung
give f_edge 0.393100 (serial), 0.393092 (2 × 2) and 0.393110 (2 × 5), a 0.002 pp spread, books
0.003–0.004 %. Back-to-back timing of that rung (26 × 40 × 24) on this machine under an external load
of ~3 on 10 cores: serial 86 s, 2 × 2 (4 ranks) 31 s (2.8×), 2 × 5 (10 ranks) 69 s — ten ranks
oversubscribe the loaded machine (load average 18 during the run). Stage 2 runs one job at a time at
2 × 2, launched 2026-09-24 07:35 in the §7.14 order: sand A3 → loam A2, A3 → loam_int A2, A3 → clay A2
(ss20, tol 1e-5) → clay A3 (ss20, tol 1e-6); log `~/parflow-runs/g0_stage2_corrected.log`. Wall-clocks
per run are appended here as they land.

Stage-2 results so far (0.25 m, 2 × 2 ranks, external load ~2–3 on the 10 cores):

| cell | rung | lever | storm | recession | f@storm | f at t_end | wall-clock |
|---|---|---|---|---|---|---|---|
| sand_int | A3 | ss5 | complete | complete | 0.0000 | 0.0000 (identity −0.0046) | 33 s |
| loam_ref | A2 | ss5 | complete (3.7 h) | **stalled** 0.0010 of 0.3 d at the PFMG restart | 0.3848 | not countable | 13382 s |
| loam_ref | A2 | ss5, recession SMG (storm reused, §7.15) | reused | **stalled** identically | 0.3848 | not countable | 1132 s |
| loam_ref | A2 | ss5, recession at dt/4 (`_recss20`, storm reused) | reused | complete (176 steps, one recovered failure) | 0.3848 | **0.3859** (identity 0.3843; books 0.16 %; f_man 0.3917) | 104 s |
| loam_ref | A3 | ss5 | complete (5.8 h) | **stalled** 0.0010 of 0.3 d at the PFMG restart | 0.3931 | not countable | 20767 s |
| loam_ref | A3 | ss5, recession at dt/4 (`_recss20`, storm reused) | reused | complete | 0.3931 | **0.3942** (identity 0.3925; books 0.18 %; f_man 0.3983) | 58 s |
| loam_int | A2 | ss5, `_recss20_mf9` | complete | complete | 0.5060 | **0.5116** (identity 0.5102; books 0.14 %) | 4100 s |
| loam_int | A3 | ss5, `_recss20_mf9` | complete | complete | 0.5260 | **0.5317** (identity 0.5303; books 0.14 %) | 2742 s |
| clay_ref | A2 | ss20, tol 1e-5, `_mf9` (recession at the storm's ss20, so no `_recss` tag) | complete (10.5 h) | complete | 0.6096 | **0.6116** (identity 0.6141; books 0.25 %) | 37799 s |
| clay_ref | A3 | ss20, tol 1e-6, `_mf9` | complete (7.1 h) | complete | 0.6248 | **0.6268** (identity 0.6263; books 0.04 %) | 25598 s |
| clay_ref | A4 | ss20, tol 1e-5, `_mf9` (§7.12 at 0.25 m) | complete (50 min) | complete | 0.6244 | **0.6264** (identity 0.6294; books 0.30 %) | 2996 s |
| loam_int | A4 | ss5, `_recss20_mf9` (§7.12 at 0.25 m) | complete | complete | 0.5310 | **0.5367** (identity 0.5354; books 0.12 %) | 6714 s |

The loam A2 storm at 0.25 m ends at f = 0.3848 against 0.3845 at 1 m (+0.03 pp): the DX effect at
this rung is at the noise level of the meters. Its cost is not spread evenly: the dump interval at
ponding onset (0.09–0.12 d) took 112 of the first 170 min, every later interval 4–5 min; the 2 × 2
speedup measured on the 1 m rung does not reach the onset interval, where the step collapses over the
whole hillslope. The recession died with ZERO accepted steps: its single step-table row (9.75e-4 d, against
the default restart step of 3e-3 d) is the attempt that exhausted the failure budget, which ParFlow logs
before quitting (KINSOL returns 8, 8, 4; corrected 2026-09-25, Codex G0-S2-05), after 200 linear-solver
convergence failures; at 1 m the same restart is 4 s of
solver time. Retry per §7.15: SMG on the recession fails at the same point after 19 min; the second
rung of the ladder, the recession's starting step cut fourfold (`_recss20`), completes it in 104 s.
**Loam A2 at 0.25 m therefore reads f = 0.3859 (edge) / 0.3843 (identity) against 0.3854 / 0.3855 at
1 m: +0.05 / −0.11 pp (six-digit values).** The DX effect at this rung is within the meters' spread (books 0.16 % at
0.25 m against 0.00 % at 1 m).

Why the recession stalled, from the source (`solver_richards.c`) and the KINSOL logs (§7.16): ParFlow
retries a failed step with dt halved only while the step's failure count is below
`Solver.MaxConvergenceFailures` (default 3), so after two halvings it prints "Time step failed" and
quits. The 0.25 m restart failed at 3e-3, 1.5e-3 and 7.5e-4 d (two Krylov failures, one line-search
failure); starting at 7.5e-4 d it needed one halving and completed. Completed recessions carry recovered
failures too (§6.8: up to 19 at 1 m, 16 in the 0.25 m clay A3), always with a longest run of ≤ 2 — the
earlier sentence here, "every completed recession shows only `KINSOL_SUCCESS`", was wrong (corrected
2026-09-25, Codex G0-S2-04); the 1 m clay A3 tol 1e-5 recession died the same way on three
`STEP_LT_STPTOL` returns, a run of 3. Linear-solver convergence failures are endemic whenever the surface
is ponded (98 % of storm iterations at 1 m, 99.8 % at 0.25 m) and are not by themselves the abort.

**Loam at 0.25 m on the registered stage-2 set (A2/A3, prereg §2):** 0.3859 → 0.3942 on the edge
meter (0.83 pp), 0.3843 → 0.3925 on the identity (0.81 pp), against 0.77 pp at 1 m; books 0.16–0.18 %;
both realizations complete. Criterion 3 holds; criterion 2 (monotone increments) needs a third rung
and is not evaluable on the registered two-rung set (the evaluator says so rather than failing it).
**DX effect at converged A3: +0.11 pp (edge), −0.07 pp (identity)** — the registered prediction was
< 2 pp. The 0.25 m grid's water-content books are looser than the 1 m grid's: sand (zero runoff)
reads an identity of −0.46 % of rain at 0.25 m against −0.02 % at 1 m, loam 0.16–0.18 % against
0.00 %; all within the 1 % tripwire. The loam storm at 0.25 m costs 5.8 h at A3 (3.7 h at A2) on 2 × 2 ranks, against 2 min at
1 m: ~170× for 16× the columns, the onset interval dominating.

**Intense loam at 0.25 m (A2/A3):** 0.5116 → 0.5317 on the edge meter and 0.5102 → 0.5303 on the
identity, an increment of 2.01 pp on both — the same shape as its 1 m A1–A3 window (1.97 pp), where
the A4 rung brought the increment to 0.51 pp. §7.12 applies per cell and per DX, so A4 at 0.25 m was
run (112 min): 0.5116 → 0.5317 → 0.5367 (edge; 2.01 then 0.50 pp) and 0.5102 → 0.5303 → 0.5354
(identity; 2.01 then 0.51 pp) — **PASS on A2–A4 at 0.25 m**, the same ladder shape as at 1 m (1.97,
0.51 pp). DX effects: loam_int A2 +0.18 / +0.04, A3 +0.22 / +0.09, A4 +0.20 / +0.08 pp (edge /
identity). **Clay A2 at 0.25 m:** 0.6116 / 0.6141 against 0.6140 / 0.6137 at 1 m, i.e. −0.24 /
+0.04 pp; the two meters at 0.25 m sit 0.25 % of rain apart (books), which is the whole spread. The
storm took 10.5 h on 2 × 2 ranks (2.8× the 0.25 m loam A2 storm; 22 min at 1 m under load). **Clay A3
at 0.25 m:** 0.6268 / 0.6263 against 0.6257 / 0.6258 at 1 m (+0.10 / +0.06 pp), books
0.04 %, 7.1 h. The 0.25 m increment on A2 is 1.52 pp (edge) / 1.22 pp (identity) against 1.17 /
1.21 pp at 1 m — the edge-meter increment is inflated by the A2 realization's 0.25 % books (its edge
meter reads 0.25 pp under its identity), the identity increment matches the 1 m ladder. Both exceed
1 pp, so §7.12 applies as it did at 1 m (where A4 brought the increment to 0.29 pp): clay A4 at 0.25 m
was run with the 1 m A4 lever (ss20, tol 1e-5) and the failure budget. **Clay at 0.25 m on A2–A4:**
0.6116 → 0.6268 → 0.6264 on the edge meter (1.52 then 0.04 pp) and 0.6141 → 0.6263 → 0.6294 on the
identity (1.22 then 0.31 pp) — **PASS on A2–A4 on both meters.** The two tol 1e-5 realizations (A2,
A4) carry 0.25–0.30 % books at 0.25 m with the edge meter reading under the identity, the tol 1e-6
realization (A3) 0.04 %; the identity ladder (1.22, 0.31 pp) reproduces the 1 m ladder (1.21, 0.27 pp)
and the edge ladder's 0.04 pp final increment is a reversal inside that books spread — smaller than the
realizations' books and NOT interpreted (the books' origin is established below, §7.18 probe). Observation not
interpreted: the 1 mm clay storm ran 12× faster than the 6 mm one at 0.25 m (50 min vs 10.5 h) and
5× faster at 1 m (232 s vs 1347 s), both at the same levers.

### Stage-2 verdicts (DX = 0.25 m; registered set A2/A3 per cell, A3 only for sand, A4 per §7.12)

| cell | 0.25 m ladder, edge (identity) | increments, pp | books | verdict |
|---|---|---|---|---|
| loam_ref | 0.3859 → 0.3942 (0.3843 → 0.3925) | 0.83 (0.81) | 0.16–0.18 % | **PASS** on the registered two-rung set (§7.17 amendment: criterion 2 not evaluable by registration) |
| sand_int | A3 0.0000 (−0.0046) | — | 0.46 % | **NULL CONTROL PASS** (edge exactly zero; identity within the 1 % tripwire; §7.17(c); books probed in §7.18 / §8) |
| loam_int | 0.5116 → 0.5317 → 0.5367 (0.5102 → 0.5303 → 0.5354) | 2.01, 0.50 (2.01, 0.51) | 0.12–0.14 % | **PASS** on A2–A4 |
| clay_ref | 0.6116 → 0.6268 → 0.6264 (0.6141 → 0.6263 → 0.6294) | 1.52, 0.04 (1.22, 0.31) | 0.04–0.30 % | **PASS** on A2–A4 |

DX effect, f(0.25 m) − f(1 m) at matching rungs, edge / identity, pp (registered: < 2 pp at converged A3):

| cell | A2 | A3 | A4 |
|---|---|---|---|
| clay_ref | −0.24 / +0.04 | +0.10 / +0.06 | −0.23 / +0.10 |
| loam_ref | +0.05 / −0.11 | +0.11 / −0.07 | — |
| loam_int | +0.18 / +0.04 | +0.22 / +0.09 | +0.20 / +0.08 |
| sand_int | — | 0.00 / −0.45 | — |

Every DX effect is within ±0.25 pp except the sand identity (−0.45 pp, the 0.25 m grid's books on a
zero-runoff cell — the solver's mass-balance error at the registered tolerance, see the §7.18 probe below). The partition at the converged skin is a column process to this
precision: the horizontal cell size does not enter it between 1 m and 0.25 m.

Wall-clock at 0.25 m (104 × 160 × 24, 2 × 2 ranks, external load ~2–3 on 10 cores): sand A3 33 s;
loam A2 3.7 h + 104 s recession retry, A3 5.8 h + 58 s; loam_int A2 68 min, A3 46 min, A4 112 min;
clay A2 10.5 h, A3 7.1 h, A4 50 min. Against 9 s–8 min at 1 m: 50–170× for 16× the columns, the
ponding-onset dump interval dominating every 0.25 m storm.

Driver defect found by the clay A2 run and fixed: the deck drops the `_recss<n>` suffix when the
recession's substeps equal the storm's, the driver did not, so it looked for `_recss20_mf9` where the
deck had written `_mf9` and reported a completed run as FAILED. The deck's tag is authoritative; the
driver now derives it with the same rule (regression test in `test_g0_report.py`). No result was
affected; the evaluator enumerates both spellings.

Chain management after this finding: the original chain's loam A3 storm was left to finish (its
storm is reusable), then the chain was retired and its recession retried at `_recss20`; the remaining
runs (loam_int A2/A3, clay A2 at ss20 tol 1e-5, clay A3 at ss20 tol 1e-6) run with the failure budget
raised to ParFlow's warning threshold (`_mf9`, eight halvings) and the recession at dt/4 (`_recss20`),
one at a time on 2 × 2 ranks. Results are appended as they land.

### The 0.25 m books (prereg §7.18 probe, registered 2026-09-25 before the runs; Codex G0-S2-06)

On the null cell at 0.25 m the identity meter reads −0.46 % of rain (0.72 m³ "stored" beyond the rain
with every face closed and zero metered runoff) against 0.01 % at 1 m; the counted 0.25 m realizations
carry 0.04–0.30 %. Two realizations of sand_int A3 at 0.25 m, everything else as the counted one, on
2 × 2 ranks (new deck: meter presence counted, per-phase KINSOL counts and the configuration saved):

| realization | tol | substeps | f_edge | f_ident | books | largest interval loss | KINSOL solves storm / rec | wall-clock |
|---|---|---|---|---|---|---|---|---|
| counted, `…_dzA3_h3_g104x160x24` | 1e-6 | 5 | 0.0000 | −0.004643 | 0.464 % | −0.046 % | (legacy summary) | 33.4 s |
| `…_tol1e-7_dzA3_h3_g104x160x24` | 1e-7 | 5 | 0.0000 | −0.000215 | 0.022 % | −0.004 % | 91 / 91, no failures | 37.2 s |
| `…_dzA3_ss20_h3_g104x160x24` | 1e-6 | 20 | 0.0000 | −0.004385 | 0.439 % | −0.051 % | 89 / 89, no failures | 30.9 s |
| 1 m counted, `…_dzA3_h3_g26x40x24` | 1e-6 | 5 | 0.0000 | −0.000100 | 0.010 % | −0.002 % | (legacy summary) | 9.6 s |

Prediction (a) held: books ≤ 0.1 % at tol 1e-7 (0.022 %, a 21× reduction). Prediction (b) held: ss20
leaves them at 0.94× (0.439 %). **The 0.25 m books are the nonlinear solver's mass-balance error at a
fixed absolute residual norm** (16× the cells at the same `ResidualTol` is a looser per-cell residual,
accumulated over the run), not a meter or reader artifact and not a leak. Consequence per §7.18: the
counted 0.25 m realizations' books — 0.04 % for clay A3 at tol 1e-6, 0.12–0.18 % for the loam cells at
1e-6, 0.25–0.30 % for the tol 1e-5 clay A2/A4 — are a tolerance-dependent meter uncertainty of this
origin and are labeled so; differences smaller than a realization's books (the clay A3 → A4 edge
reversal of 0.04 pp) are not interpreted. Two things the probe does not say: whether the PARTITION of a
runoff-producing cell moves at 1e-7 (the sand cell has no runoff to move; a tighter-tolerance clay or loam
rung at 0.25 m costs hours and is unmeasured), and that ss20 refines the run — with Growth stepping the
substep count sets the phase-START step and the floor, not the number of steps (89 vs 91 solves), which is
why `_recss20` works as a restart lever (§6.8) and not as a time-truncation probe.

## 6. What the corrected matrix taught (replaces the pre-review §3)

1. **The 1–2 % "books" were an unmetered inflow, not solver drift.** The deck's default
   `DirEquilRefPatch` toe face at 0.2 m head fed the ψ = −150 m columns: 1.93 % of rain in clay, 0.97 %
   in loam, 1.08 % in sand (review G0-1, §7.5). Closed, the books read 0.00–0.04 % on every counted
   rung and the partition moved by ≤ 0.1 pp. The earlier claim that "ParFlow's books on dry clay close
   to ~2 %, not 1 %" is withdrawn.
2. **In-place reruns spliced realizations** (review G0-2, §7.6): the pre-review ss80 "clean" clay
   A1/A3 were ss20 storms with ss80 recessions. Every pre-correction realization is void (appendix A);
   the drivers now clean the run directory, the deck reads only its own dumps and stamps each phase.
3. **A diverged solve can still dump every frame** (the pre-correction clay A3 ss20 lost 14.8 % of the
   rain at rain-off with all 41 frames present). On the corrected construction the three stalled clay
   realizations are caught twice: by the phase stamp (storm reached 0.566 / 0.427 d; recession 0.0027 d)
   and by the signed loss diagnostic (+10 %, +30 %). Both stay in the evaluator.
4. **Dry clay converges, one rung later than loam.** Runoff rises as the skin thins (18 → 1 mm:
   0.582 → 0.629): the coarse top cell over-admits the early sorptive intake into wilting-point clay.
   Loam rises too (+3.0 pp, 18 → 2 mm) and the intense loam storm most of all (+7.9 pp, 18 → 1 mm):
   the direction is the opposite of the in-house FEM's unit cell (coarse over-predicted runoff), whose
   1 m column carried a water table. Recorded, not interpreted further.
5. **The working solver lever on dry clay is the tolerance, not the preconditioner.** With the face
   closed, clay A1 and A2 stall mid-storm at ss20 / tol 1e-6 (both with PFMG and with the SMG-storm
   two-lever realization) and complete at tol 1e-5; A3 completes at tol 1e-6 but its tol 1e-5 twin dies
   at the restart into the recession after 0.0027 d; A4 completes at tol 1e-5. The lever moves the answer
   by ≤ 0.003 pp where both realizations exist. The B′ record's KINSOL plateau at fnorm ≈ 4e-6 (review
   G0-7) is the mechanism. **Design input for W3/W4:** every sidecar chunk is a restart, and the lever
   that completes a phase differs between phases, so the chunk driver needs a per-chunk retry ladder
   (tol 1e-6 ↔ 1e-5, ss20) rather than one fixed setting. Item 8 names the mechanism.
8. **A "stall" is ParFlow's three-strikes rule** (found on the 0.25 m loam A2 recession, §5 and prereg
   §7.16 with its 2026-09-25 correction): a step gets three attempts, dt halved between them, and the run
   ends on the third consecutive failure — the abort is a failure RUN, not a failure count. Every KINSOL
   log re-read by numeric return code (Codex G0-S2-04): completed phases carry recovered failures (up to
   19 in a 1 m clay recession, 253 in the 0.25 m clay A3 storm) with a longest run of ≤ 2; the stalled
   phases end on a run of 3 (1 m clay storms: final code 7; the 1 m clay A3 tol 1e-5 recession: 3, 3, 3;
   the 0.25 m loam recessions: 8, 8, 4 and 8, 8, 8 — zero accepted steps, the single table row being
   the failed attempt). No completed `_mf9` realization used its extra budget: that lever rescued nothing
   here; the loam recessions were rescued by the smaller restart step (`_recss20`, longest run 1) and the
   0.25 m clay runs would have completed under the default. `_mf9` is an available retry policy, not a
   demonstrated cure, and whether a rescue by extra budget changes the answer is unmeasured (the measured
   lever effect is 0.003 pp, at 1 m, at rain-off). The summary now stores per-phase solves / failures /
   longest run / final code, and a phase counts as complete only with a successful final solve. The 1 m
   clay ladder stands as evaluated.
6. **The wall-clock on this Mac is a load measurement.** The same clay rung class takes ~4 min with
   two concurrent runs, ~7.5 min with six, and ~22 min with four plus a 4-rank MPI job, at similar step
   counts (244–304 storm rows). Cost estimates for stage 2 and W5 must be taken on a quiet machine.

## 7. Consequence for the plan (prereg §6)

- **Stage 1 PASS in all cells at 1 m.** By §6 the host skin for W3/W4 at 1 m is package A3: 2 mm top
  cell, growth 1.5 capped at 0.3 m, NZ = 24 to H = 3 m (`g0_profiles.dz_profile("A3")`). A2 (6 mm) is
  admissible for loam-class cells only (A2–A3 0.77 pp); clay and the intense storm need A3 (A3–A4
  0.29 and 0.51 pp).
- **Package B and the proposed 1-D column closure are withdrawn.** The pre-review clay "FAIL" was the
  open face, the spliced directories and the tolerance floor, not the physics; B was run early
  (§7.4) and is void with the rest of appendix A. No skin closure is needed at 1 m.
- **PASS at both DX (§6 first bullet), scoped (Codex G0-S2-07):** the partition does not depend on DX
  between 1 m and 0.25 m (§5) on THIS construction — kinematic `OverlandFlow`, dry uniform antecedent,
  every face closed, no features, one storm plus recession. The plan's host (§3.1) names
  `OverlandDiffusive`, and the W3 keys record (§3.3) leaves the routing model to Arik's decision
  (kinematic + sump/sidecar spill, or diffusive + perimeter berm). The A3 skin transfers to the chosen
  routing only after a partition check on that construction (one loam and one clay A3 rung at 1 m,
  minutes each; prereg §7.17). Sump routing, chunked exchange, seasons and acre-scale dense performance
  are their own gates; A3 is the tested working candidate with A4 as its refinement comparator, not a
  soil-independent guarantee.
- **Cost (Codex G0-S2-08; runtime table from the driver logs, `g0_report.py --runtime`):** the figures
  below are per EVENT as launched (storm + 0.3 d recession) on 2 × 2 ranks of this loaded Mac (external
  load 2–3 on 10 cores, not logged per run); the per-day columns are derived from them, and any area
  scaling is an assumption, not a measurement (no acre grid or chunked run was timed).

  | cell | rung (levers) | ranks | event s | storm d | rec d | h / event | h / simulated day | h / storm-day |
  |---|---|---|---|---|---|---|---|---|
  | clay_ref | A2 (tol 1e-5, ss20, mf9) | 4 | 37 798.5 | 0.60 | 0.30 | 10.50 | 11.67 | 17.50 |
  | clay_ref | A3 (ss20, mf9) | 4 | 25 597.5 | 0.60 | 0.30 | 7.11 | 7.90 | 11.85 |
  | clay_ref | A4 (tol 1e-5, ss20, mf9) | 4 | 2 995.8 | 0.60 | 0.30 | 0.83 | 0.92 | 1.39 |
  | loam_ref | A2 (storm 13 381.5 s + recession retry 103.8 s) | 4 | 13 485.3 | 0.60 | 0.30 | 3.75 | 4.16 | 6.24 |
  | loam_ref | A3 (storm 20 767.3 s + recession retry 58.1 s) | 4 | 20 825.4 | 0.60 | 0.30 | 5.78 | 6.43 | 9.64 |
  | loam_int | A2 (recss20, mf9) | 4 | 4 100.0 | 0.15 | 0.30 | 1.14 | 2.53 | 7.59 |
  | loam_int | A3 (recss20, mf9) | 4 | 2 741.8 | 0.15 | 0.30 | 0.76 | 1.69 | 5.08 |
  | loam_int | A4 (recss20, mf9) | 4 | 6 713.8 | 0.15 | 0.30 | 1.86 | 4.14 | 12.43 |
  | sand_int | A3 | 4 | 33.4 | 0.15 | 0.30 | 0.01 | 0.02 | 0.06 |

  At 1 m the same cells take 9 s (sand) to 22 min (clay A2 under four runs plus MPI) per event (§2, §5).
  For the A3 skin the measured 0.25 m quarter-acre cost is 0.8–7.1 h per event (5–12 h per storm-day).
  The earlier "0.8–10.5 h per storm-day … acre grid 3–40 h per storm-day" mixed per-event costs, the A2
  and A4 extremes and an untested linear area scaling; it is withdrawn. The clay A4 storm (418 successful
  solves) ran faster than A3 (752) at a different tolerance: not a controlled mesh-only comparison.
  **Decision for Arik:** dense mode for single-storm design checks, sparse mode (1 m, minutes per storm)
  for seasons and sweeps — or a bigger machine; a quiet-machine benchmark of the chosen A3 / routing /
  chunk configuration is performance work before any season or acre commitment.
- **Solver policy for the sidecar** (item 5 above) goes into the W3/W4 pre-registration.

## 8. Codex review (2026-09-25) — findings and resolutions

Review: handoff `G0_stage2_review_handoff__2026-09-24.md` §10 (structured JSON, audited inventory with
SHA-256 of every summary, nine findings). Every executable claim reproduced on re-check; all nine upheld.
Fixes: `8a13bdb` (code + prereg §7.15/§7.16 corrections, §7.17, §7.18), this record, plan §12, handoff §11.

| Finding | Resolution |
|---|---|
| **01 (P1)** evaluator exceptions applied without cell / grid context (four executed counterexamples passed) | `g0_report.evaluate(fracs, cell, dx, meter)`: registered sets per prereg §2; null control is its own verdict (edge exactly zero, identity within the 1 % tripwire, actual values printed); A4 window only on the §7.12 trigger (1 m: > 1 pp while decreasing; 0.25 m: > 1 pp, deviation 14); per-criterion PASS / FAIL / NOT_EVALUABLE; the selected realization of every rung named. The four counterexamples are now NOT_EVALUABLE or leave the window unchanged (tests). |
| **02 (P1)** §2's two-rung stage-2 matrix contradicts §4's three-rung criteria; the single-rung null rule was added after the result | Explicit amendment, prereg §7.17: stage 1 = trend, stage 2 = fine-rung difference + DX effect (criterion 2 not evaluable by registration), sand = null control; the single-rung rule withdrawn. No loam A4 rerun (registered as the route to literal compliance if ever required). §1 and §5 say "reconciled", not "unchanged". |
| **03 (P2)** ss5 / ss20 share a tag; the driver skipped on summary existence; reuse validated the tag, not the storm settings | Storm substeps tagged `_ss<n>` (deck `PF_TAG_SUBSTEPS=1`, G0 driver; reference names unchanged; the 30 legacy files read by their own `substeps`); summary stores its configuration string, deck hash, process count, storm substeps inherited from the source's own keys (mismatch refused), meter-presence count, per-phase KINSOL counts; driver skips only complete + same configuration, archives a stalled same-configuration attempt to `attempts/`, refuses another configuration under the same name and any tag whose storm a summary reuses. |
| **04 (P2)** failure-budget claims overstated | §6.8 rewritten; prereg §7.16 corrected: completed recessions carry recovered failures; longest failed run ≤ 2 in every completed phase; no completed `_mf9` run used its extra budget; `_recss20` (the phase-start step) is the rescue lever; answer-invariance measured only at 1 m (0.003 pp, rain-off); the return code is read numerically (code 7 has no label). |
| **05 (P2)** a final step-table row is not an accepted step | `pf_logs.phase_complete` = table time AND a successful final KINSOL return; `reached` (attempted) vs `accepted`; the deck stamps phases with it; "one accepted step" corrected to zero (§5, prereg §7.15). Re-verified: all 24 counted phases end on return code 1. |
| **06 (P2)** fine-grid books limit precision claims; missing vs zero meter indistinguishable | Both meters kept; §7.18 probe run (above): the books are the solver's mass-balance error at a fixed absolute tolerance → labeled a tolerance-dependent meter uncertainty; the clay A3 → A4 edge reversal is not interpreted. Deck counts missing overlandsum files after t = 0 (inadmissible if > 0; a zero array is a valid meter); the 30 legacy summaries verified by hand. |
| **07 (P1)** G0 supports the kinematic featureless partition, not the dense-network host | §1 and §7 scoped: kinematic `OverlandFlow`, closed faces, dry antecedent, no features. The routing model is Arik's decision (W3 keys record §3.3); the A3 skin transfers only after a partition check on that routing (loam + clay A3 at 1 m, minutes; prereg §7.17). No W4 / V1c / sump work is authorized by this review. |
| **08 (P2)** runtime units mixed per-event and per-storm-day; acre scaling unmeasured | §7 runtime table (event seconds, phase durations, ranks, storm reuse; derived h per simulated day and per storm-day; `g0_report.py --runtime`); the "3–40 h per acre storm-day" withdrawn; area scaling labeled an assumption. |
| **09 (P3)** 18 not 17 summaries at 1 m; 192 not 191 tests; 16:33:37 vs "16:40"; lowest-books selection picked the SMG clay A2 duplicate | All corrected in place with the original text kept; selection rule frozen (fewest non-default levers, then lowest books) so the counted clay A2 is the PFMG realization the provenance table names; alternatives and their spread printed. |

One pointer in the review does not resolve: `test_g0_report.py:132` (the file had 115 lines at the
reviewed commit). Nothing in the review's numbers was found wrong.

## Appendix A — pre-correction realizations (VOID as evidence; kept for the audit trail)

Open toe face (`DirEquilRefPatch` at 0.2 m head), lever reruns in shared directories (spliced), Manning
edge meter. Quoted from the superseded record; do not cite these as G0 evidence.

Loam and sand (ss5, PFMG): loam A1/A2/A3 f_edge 0.3622 / 0.3860 / 0.3936, identity 0.3530 / 0.3759 /
0.3840, books 0.92–1.01 %; sand 0.0000 at every rung, books 1.0–1.2 %.

Dry clay ladder (f_edge / f_ident / books %): A1 ss5 stalled 0.548 / 0.593 / 4.5; A1 ss20 0.5825 /
0.5631 / 1.94; A1 ss20 + SMG stalled 0.442 / 0.685 / 24.3; A1 ss80 0.5830 / 0.5631 / 2.00 (spliced);
A2 ss5 stalled 0.598 / 0.585 / 1.4; A2 ss20 stalled 0.583 / 0.625 / 4.2; A2 ss20 + SMG stalled 0.609 /
0.595 / 1.4; A2 ss80 stalled (spliced) 0.583 / 0.625 / 4.2; A2 ss80 + Walker2 stalled 0.424 / 0.763 /
33.9; A3 ss5 stalled 0.451 / 0.759 / 30.8; A3 ss20 all frames but 14.8 % lost at rain-off 0.6267 /
0.7587 / 13.2; A3 ss20 + SMG stalled 0.574 / 0.652 / 7.7; A3 ss80 (spliced) 0.6263 / 0.6062 / 2.01;
B (50 mm) ss20 0.5221 / 0.4994 / 2.27. Pre-correction 0.25 m loam A2/A3: killed at 3 of 41 dumps.
