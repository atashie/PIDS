# G0 host-skin gate — review handoff for the Codex pass (2026-09-24/25) — FINAL: stages 1 and 2 landed

> **Codex review added 2026-09-25:** see section 10 for the independent findings, structured JSON and evidence hashes. The original handoff below is preserved; its unqualified PASS claim is not the review verdict.

**Purpose.** One map of everything done since the adversarial review of W0 + G0 landed
(`W0_G0_adversarial_review__2026-09-23.md`): each edit, each code change with a file:line pointer,
the reason for it, and the results that have landed. Arik reviews this with Codex before anything
proceeds (no W4, no V1c refinement, no sump work until then). The last stage-2 run (clay A4 at
0.25 m) landed 2026-09-25 13:26; nothing is pending. **Claimed verdict: G0 PASS by the registered
criteria (prereg §4 with §7.1 and §7.12) at both DX; the gate is called only after this review.**

**Governing documents.** Plan rev. 3 `docs/plans/2026-09-23-represented-network-plan.md` (§12 log);
pre-registration `docs/plans/2026-09-23-G0-host-skin-gate-prereg.md` (§7 deviations 5–16 are this
arc); record `validation/sanity/G0_host_skin_gate__2026-09-23.md` (rewritten after the review; §2
provenance table, §3 storm-end ladder, §4 predictions vs outcomes, §5 stage 2, §6 findings, §7
consequences, appendix A = void pre-review realizations).

**Run data (not in git).** `~/parflow-runs/g0/{runs,summaries,logs}/`; every realization has one
directory named by its tag, its own `.pfidb` stamps, ParFlow `.out.log` step tables and
`.out.kinsol.log`; summaries are `trench_<tag>.npz`. `parflow/cases/run_g0_local.py report`
prints every realization and the verdicts.

## 1. Commit map (this arc, oldest first)

| commit | what | files | prereg |
|---|---|---|---|
| `c9b5ca3` | review integration: closed toe face (`PF_NOGW=1`), run-dir hygiene, own-dump filter, phase stamps, provenance fields, original criteria restored, signed loss diagnostic, W0 record wording, FO-SS checks | deck, `pf_logs.py` (new), `run_g0_local.py`, `g0_report.py`, `feature_analysis.py`, `extract_reference_series.py`, `run_reference_set.py`, tests, prereg §7.5–9, W0 record, series MANIFEST | §7.5–7.9 |
| `85282ec` | runoff metered with `overlandsum`; tol 1e-5 lever; A4 (1 mm) ladder extension; `PF_P`/`PF_Q` topology | deck, `g0_report.py`, `run_g0_local.py`, `g0_profiles.py`, tests | §7.10–7.13 |
| `7bce912` | drivers copy `pf_logs.py` beside the deck | drivers | — |
| `0d62feb` | corrected stage-1 record (all four cells), plan §12 rows, stage-2 starting levers | record, plan, prereg | §7.14 |
| `f46907f` | recession-only rerun that reuses a completed storm (`PF_STORM_FROM`); recession-only substeps/tolerance levers | deck, `pf_logs.py`, `run_feature_sweep.py`, `g0_report.py`, `run_g0_local.py`, tests | §7.15 |
| `d89dbba` | the stall mechanism (ParFlow's per-step failure budget) and its tagged levers `PF_MAXFAIL` / `PF_REC_MAXFAIL` | same set | §7.16 |
| `ff47fe1`, `fbb8bc0` | stage-2 results so far in the record; evaluator: registered two-rung stage-2 set + DX-effect line | record, `g0_report.py`, tests | — |
| `85d9510` | driver derives the deck's exact tag (found by the clay A2 run: the deck drops `_recss<n>` when equal to the storm's substeps; the driver reported a completed run FAILED) | `g0_report.py`, `run_g0_local.py`, test | — |
| `5b573fb`, `98b8ea7`, `e6a8e54` | stage-2 results as they landed (record §5) | record | §7.12 applied at 0.25 m to loam_int and clay |
| final (see appendix) | evaluator: single registered rung null (sand at 0.25 m); record close-out (verdict tables, DX effect, consequences); plan §12 row; this handoff | `g0_report.py`, test, record, plan, handoff | — |

Commit timestamps (for the "logged before evaluated" checks in §3): appended at the end of this file.

## 2. Construction and hygiene (review G0-1/G0-2) — what changed and why

| Change | Where | Why |
|---|---|---|
| Outlet face closed: every stage-1/2 run sets `PF_NOGW=1` (all faces `FluxConst 0`) | `g0_report.env_for` (`g0_report.py:43`); deck `feature_trench_tiltedv.py:463`; tag `_nogw` (`:694`) | the deck's default `DirEquilRefPatch` toe face at 0.2 m head fed the ψ = −150 m columns: 1.93 % of rain in clay, 0.97 % loam, 1.08 % sand = the "books" the review flagged |
| One directory per realization, cleaned before a run | `run_g0_local.clean_run_dir` (`run_g0_local.py:41`) | lever reruns in a shared directory spliced storms and recessions (review G0-2) |
| The deck reads only its own dumps | `_own_press_files` (deck `:557`) via `pf_logs.own_dumps` (`pf_logs.py:45`): dumps older than the run's own `.pfidb` are ignored | same |
| Phase stamps: reached time per phase from the run's own step table; INCOMPLETE printed; saved | deck `:733–777`, `pf_logs.reached` (`:29`); npz `phases_reached/complete` (deck `:820`); `feature_analysis.analyze_run` (`:460`) marks `stalled` | a diverged solve can dump every frame (pre-review clay A3 ss20 lost 14.8 % of rain with 41 frames present) |
| Provenance in every summary: `substeps`, `rec_precond`, `rec_substeps`, `rec_tol`, `maxfail`, `rec_maxfail`, `storm_source`, phases | deck `:818–820` | the report must know what produced each number |
| Signed per-interval loss diagnostic | `g0_report.runoff_fraction` (`:106`) | an unmetered inflow (the face) is visible as a negative loss |
| Original criteria restored: books ≤ 1 % admission (`:100`, `main`), three-rung rule | `g0_report.py` | deviation 3 (1.5 %) retired once the face was the cause |

Pre-review realizations are void as evidence and are quoted in the record's appendix A only.

## 3. Ladder and meters (review G0-3/G0-7, and after)

| Change | Where | Why / check |
|---|---|---|
| Runoff metered with ParFlow's `overlandsum` (solver boundary flux); Manning reconstruction kept as `f_man` | `g0_report.runoff_fraction` (`:92–109`) | `overlandsum` = identity to 0.00–0.04 % of rain; Manning over-counts 0.2–4 % (19 mm ponds) |
| Tolerance rung `tol 1e-5` (tag `_tol1e-5`) for clay A1/A2 | `g0_report.LEVERS` (`:35`), deck `:139` | KINSOL plateau at fnorm ≈ 4e-6 vs tol 1e-6 (review G0-7); lever effect measured ≤ 0.003 pp where two realizations of a rung exist |
| A4 (1 mm top) extension: when a cell's A3 increment is > 1 pp and decreasing, the same three-rung rule is applied to A2/A3/A4 | `g0_report.evaluate` (`:113`), `g0_profiles.G0_RUNGS` (`:14`) | logged 16:40 on the loam_int result (`85282ec`); the clay A2 value it was later applied to did not exist until 16:53 — **check the commit timestamp against the run log times** (`~/parflow-runs/g0/logs/clay_*tol1e-5_dzA2*.log` mtime 16:53) |
| `PF_P`/`PF_Q` MPI topology, untagged | deck `:229`, driver `--procs` (`:107`) | answer-invariant to 0.002 pp on the 1 m loam A3 rung (serial / 2 × 2 / 2 × 5); 2 × 2 2.8× faster on the loaded Mac |
| Evaluator selection rule: per rung, the cleanest COMPLETE realization with books ≤ 1 % (lowest books) is counted; every realization is printed | `g0_report.main` (`:159–170`) | a registered rule, but a reviewer should ask whether "lowest books" could ever pick a different answer — on this matrix the duplicates agree to ≤ 0.003 pp |

## 4. Stage 1 (DX = 1 m) — landed results (record §1–§4)

| cell | f at t_end, edge meter (`overlandsum`) | increments (pp) | books | verdict |
|---|---|---|---|---|
| loam_ref | 0.3627 → 0.3854 → 0.3931 | 2.27, 0.77 | 0.00 % | PASS on A1–A3 |
| sand_int | 0.0000 × 3 | 0, 0 | 0.01–0.02 % | PASS as the no-runoff null (mis-specified cell, §7.8) |
| loam_int (added §7.8) | 0.4561 → 0.5098 → 0.5295 → 0.5346 | 5.37, 1.97, 0.51 | 0.00 % | PASS on A2–A4 (§7.12); misses A1–A3 by 0.97 pp |
| clay_ref | 0.5822 → 0.6140 → 0.6257 → 0.6286 | 3.18, 1.17, 0.29 | 0.00–0.04 % | PASS on A2–A4 (§7.12); misses A1–A3 by 0.17 pp |

Identity meter agrees (record §1). Storm-end ladder for clay 0.5799 / 0.6117 / 0.6233 / 0.6263 — the
recession adds a uniform +0.23 pp and moves no increment (record §3). Registered predictions were wrong
in DIRECTION for clay and loam (runoff rises with skin refinement) and right in magnitude (record §4).
Lever mix in the counted clay ladder: A1/A2/A4 at tol 1e-5, A3 at tol 1e-6 (its tol 1e-5 twin matches
at rain-off to 0.003 pp and stalls in recession — now understood, §6 below).

## 5. Stage-2 machinery (why it exists, what it is, where)

**Trigger.** The 0.25 m loam A2 storm took 3.7 h and ended at f = 0.3848 (+0.03 pp on the 1 m rung);
its recession then died 0.001 d after the restart. Rerunning a 4 h storm to retry a 1 min recession
is waste, and a retry in the same directory is exactly the splice the review condemned.

| Change | Where | What it does | Why it is not a splice |
|---|---|---|---|
| `PF_STORM_FROM=<source run dir>` | deck `:227`, `:715–731` (checks), `:733–781` (phase loop) | skips the storm phase; reads the SOURCE's storm frames in place (own-dump filter of the source); copies the source's final storm pressure into the new run dir as the recession IC (`r.dist` when parallel); saves `storm_source` | the source must be the same tag minus recession levers (`pf_logs.strip_rec_levers`, `pf_logs.py:57`) and its own step table must reach the full storm duration (`pf_logs.phase_complete`, `:64`); nothing is re-run in place; the new realization has its own tag and directory; its storm-end fraction must equal the source's (0.3848 = 0.3848) |
| recession-only levers `PF_REC_SUBSTEPS` (`_recss<n>`), `PF_REC_TOL` (`_rectol<v>`), plus the existing `PF_REC_PRECOND` (`_rec<PC>`) | deck `:222–223`, `:741`, `:767`; tags `:654–658`; mirror `run_feature_sweep.tag_for` (`:270–273`) | change the recession phase only | every lever is in the filename; the evaluator enumerates them (`g0_report.LEVERS`, `:35`) and prints `storm<-` on reused-storm realizations |
| failure budget `PF_MAXFAIL` (`_mf<n>`, both phases) / `PF_REC_MAXFAIL` (`_recmf<n>`) | deck `:224–226`, `:528`, `:769`; tags `:660–662`; driver `--maxfail/--rec-maxfail` (`:111–112`) | sets `Solver.MaxConvergenceFailures` (ParFlow default 3) | changes only whether a run completes (a completed run never used the spare budget); tagged anyway |
| driver `--storm-from`, `storm_source()` | `run_g0_local.py:59`, `:68–96`, `:113` | derives the source tag (no recession levers), refuses without a complete storm | |
| evaluator: registered two-rung stage-2 set; DX-effect line | `g0_report.evaluate` (`:113–124`), `main` (`:183`) | prereg §2 registers stage 2 as A2/A3: criterion 3 decides, criterion 2 is "not evaluable", not a fail | a reviewer should confirm §2 and §4 of the prereg read that way |

Tests: `test_pf_logs.py` (strip/complete), `test_sweep_tags.py` (suffix order and suppression),
`test_g0_report.py` (tags, lever table has no duplicates, storm source needs a complete storm, two-rung
rule). Suite: 191 passed (`parflow/cases`). [Correction 2026-09-25: 192 at the reviewed commit `4b3df40` (Codex
G0-S2-09); 201 after the review fixes `8a13bdb`.]

## 6. The stall mechanism (prereg §7.16; record §5 and §6.8)

ParFlow retries a failed step with dt halved only while the step's failure count is below
`Solver.MaxConvergenceFailures` (default 3): `~/parflow/src/pfsimulator/parflow_lib/solver_richards.c`
lines ~2965 (`conv_failures = 0` per step), ~3005 (`new_dt = 0.5 * dt`), ~3387–3406 (abort on the
third failure, "Time step failed"). KINSOL logs show it: the 0.25 m loam A2 recession = three solves
(`KINSOL_KRYLOV_FAILURE` ×2, `KINSOL_LNSRCH_NONCONV`) then abort; the SMG retry identical (19 min);
the 1 m clay A3 tol 1e-5 recession = three `STEP_LT_STPTOL` on its third step; every completed
recession = `KINSOL_SUCCESS` only. Linear-solver convergence failures are endemic whenever the surface
is ponded (98 % of storm iterations at 1 m, 99.8 % at 0.25 m) and are not by themselves the abort.
Consequence: the 1 m clay "stalls" were this abort; the tolerance rung avoided it by producing fewer
failures. The 1 m ladder is not rerun (lever-invariant to 0.003 pp).

## 7. Stage 2 (DX = 0.25 m) — landed results

| cell | rung | realization | storm | recession | f edge / identity at t_end | books | wall-clock |
|---|---|---|---|---|---|---|---|
| sand_int | A3 | ss5 | ok | ok | 0.0000 / −0.0046 | 0.46 % | 33 s |
| loam_ref | A2 | ss5 | ok, 3.7 h | stalled (3 strikes) | — | — | 13382 s |
| loam_ref | A2 | recession SMG, storm reused | reused | stalled identically | — | — | 1132 s |
| loam_ref | A2 | recession at dt/4 (`_recss20`), storm reused | reused | ok | **0.3859 / 0.3843** | 0.16 % | 104 s |
| loam_ref | A3 | ss5 | ok, 5.8 h | stalled (3 strikes) | — | — | 20767 s |
| loam_ref | A3 | `_recss20`, storm reused | reused | ok | **0.3942 / 0.3925** | 0.18 % | 58 s |
| loam_int | A2 | ss5 `_recss20_mf9` | ok | ok | **0.5116 / 0.5102** | 0.14 % | 4100 s |
| loam_int | A3 | ss5 `_recss20_mf9` | ok | ok | **0.5317 / 0.5303** | 0.14 % | 2742 s |
| loam_int | A4 | ss5 `_recss20_mf9` (§7.12 at 0.25 m) | ok | ok | **0.5367 / 0.5354** | 0.12 % | 6714 s |
| clay_ref | A2 | ss20 tol 1e-5 `_mf9` (recession at the storm's ss20 → no `_recss` tag) | ok, 10.5 h | ok | **0.6116 / 0.6141** | 0.25 % | 37799 s |
| clay_ref | A3 | ss20 `_mf9` | ok, 7.1 h | ok | **0.6268 / 0.6263** | 0.04 % | 25598 s |
| clay_ref | A4 | ss20 tol 1e-5 `_mf9` (§7.12 at 0.25 m) | ok, 50 min | ok | **0.6264 / 0.6294** | 0.30 % | 2996 s |

Loam at 0.25 m on the registered A2/A3 set: 0.83 pp (edge) / 0.81 pp (identity) → PASS; DX effect at
A3 +0.11 / −0.07 pp (registered < 2 pp). Cost: the 0.25 m storm is ~170× the 1 m storm for 16× the
columns, concentrated in the ponding-onset dump interval (112 of the first 170 min of loam A2).

Stage-2 verdicts (evaluator output, `run_g0_local.py report`): loam PASS (two-rung set, 0.83 / 0.81 pp);
sand PASS as the null (single registered rung, f = 0); loam_int PASS on A2–A4 (2.01, 0.50 pp; identity
2.01, 0.51); clay PASS on A2–A4 (edge 1.52, 0.04 pp; identity 1.22, 0.31 pp). DX effect, edge /
identity, pp: clay A2 −0.24 / +0.04, A3 +0.10 / +0.06, A4 −0.23 / +0.10; loam A2 +0.05 / −0.11, A3
+0.11 / −0.07; loam_int A2 +0.18 / +0.04, A3 +0.22 / +0.09, A4 +0.20 / +0.08; sand A3 0.00 / −0.45.
Full tables in the record §5 ("Stage-2 verdicts"). Costs: 0.25 m storms are 50–170× the 1 m storms.

**G0 call claimed:** PASS at both DX by prereg §4 with §7.1 (null rule) and §7.12 (A4 extension, applied
at 0.25 m to loam_int and clay exactly as at 1 m). Consequence (prereg §6 first bullet): the host may
run dense where the design demands it, same A3 skin; cost is the constraint (record §7).

## 8. What the reviewer should try to break (my own list)

1. The A4 extension (§7.12) applied to clay: was it logged before the clay A2 value existed? Checked:
   commit `85282ec` 2026-09-23 16:33:37 −04:00 (the first commit containing "A4 extension" in the
   prereg); the clay A2 tol 1e-5 summary and log were written at 16:53:45–46. The corrected clay A3
   (tol 1e-6, 0.6257) existed at 16:29 and A1 had stalled, so no A1–A3 increment was known at 16:33.
   Codex should re-derive this from `git log -S"A4 extension"` and the file mtimes. If it fails, the
   honest clay verdict is FAIL by 0.17 pp on A1–A3.
2. The two-rung stage-2 evaluation: does prereg §2/§4 support "criterion 2 not evaluable" at 0.25 m,
   or should a third rung (A1 or A4) be run before calling the DX effect?
3. Storm reuse (`PF_STORM_FROM`): read deck `:715–781` for any path by which frames from a different
   construction could enter; confirm the storm-end fraction equality on the reused realizations.
4. The failure-budget lever: is "a completed run never used the spare budget" airtight? (The
   `_recss20` loam A2 recession recovered from ONE failure inside the default budget.)
5. The mixed-tolerance clay ladder (A3 at 1e-6, the rest at 1e-5): is 0.003 pp at rain-off enough
   evidence of lever invariance for the t_end read?
6. Books at 0.25 m are looser (0.16–0.46 %) than at 1 m (≤ 0.04 %): meter noise or a real leak?
7. The evaluator's "lowest books among complete realizations" selection.
8. The sand null: the cell cannot run off by construction (§7.8); is keeping it as a PASS row misleading?
9. Wall-clocks are load measurements (2–6 concurrent runs; MPI); the runtime bar is met either way.
10. Pre-review realizations declared void: is anything from appendix A still cited anywhere?
11. The driver tag defect (`85d9510`): the deck's tag is authoritative and the evaluator reads both
    spellings; confirm no realization was double-counted or lost (summaries dir vs the report's rows).
12. Clay at 0.25 m: the two tol 1e-5 realizations (A2, A4) carry 0.25–0.30 % books with the edge meter
    under the identity; the edge ladder's last increment (0.04 pp) is a reversal inside that spread while
    the identity ladder (1.22, 0.31) reproduces the 1 m ladder (1.21, 0.27). Is a PASS on both meters
    honest here, or should the clay 0.25 m call rest on the identity meter alone?
13. The single-rung null rule for sand at 0.25 m was added to the evaluator AFTER the sand result
    existed (the registered set is A3 only; the rule is "f = 0 on that rung"). It changes no number;
    check that it cannot pass anything else.
14. The 1 mm clay storm ran 12× faster than the 6 mm one at 0.25 m (and 5× at 1 m). Unexplained;
    does it point at anything about the A2 realizations?

## 9. Open decisions (unchanged; not started, per instruction)

Sump routing (W3 keys record §3.3); V1c refinement pre-registration; sidecar solver policy
(per-chunk retry ladder: `_mf9` + `_recss20`-style restart step, record §6.5/§6.8); dense mode after
the clay 0.25 m result and cost.

## Appendix — commit timestamps (oldest at the bottom; the commit that adds this appendix is not listed)
- `881d211` 2026-09-25 13:29:28 -0400 — G0 stage 2 COMPLETE: clay A4 @ 0.25 m 0.6264/0.6294 (50 min) → clay PASS on A2–A4 at 0.25 m; all four cells pa
- `e6a8e54` 2026-09-25 12:36:31 -0400 — record(G0): clay A3 @ 0.25 m 0.6268/0.6263 (+0.11/+0.05 pp vs 1 m; 7.1 h); increment on A2 1.52/1.22 pp > 1 pp
- `98b8ea7` 2026-09-25 11:01:29 -0400 — record(G0): loam_int @ 0.25 m PASSES on A2–A4 (0.5116→0.5317→0.5367; 2.01, 0.50 pp; DX effect +0.20/+0.08 pp a
- `5b573fb` 2026-09-25 09:09:01 -0400 — record(G0): stage 2 — loam_int A2/A3 @ 0.25 m (0.5116→0.5317, 2.01 pp → A4 per §7.12 launched), clay A2 @ 0.25
- `85d9510` 2026-09-25 09:09:01 -0400 — G0 driver: derive the deck's exact tag (the deck drops _recss<n> when it equals the storm's substeps; the driv
- `be81333` 2026-09-24 17:16:52 -0400 — handoff: A4-extension timing verified from git and file mtimes
- `6eba5e7` 2026-09-24 17:16:21 -0400 — G0: review handoff DRAFT for the Codex pass (commit map, file:line pointers, rationale, landed results; stage-
- `fbb8bc0` 2026-09-24 17:06:43 -0400 — G0 stage 2: loam @ 0.25 m PASSES the registered two-rung set (0.3859→0.3942, 0.83 pp; DX effect at A3 +0.11/−0
- `ff47fe1` 2026-09-24 13:32:54 -0400 — record(G0): stage 2 so far — sand null; loam A2 @ 0.25 m f 0.3859/0.3843 vs 0.3854/0.3855 at 1 m (+0.05/−0.12 
- `d89dbba` 2026-09-24 13:32:01 -0400 — G0: the stall mechanism — ParFlow aborts a step after 3 failed attempts (Solver.MaxConvergenceFailures, two ha
- `f46907f` 2026-09-24 11:24:53 -0400 — G0: recession-only rerun from a completed storm (prereg §7.15) — deck PF_STORM_FROM reuses the same constructi
- `0d62feb` 2026-09-24 07:34:00 -0400 — record(G0): corrected stage 1 PASSES in all four cells at 1 m — clay 0.5822→0.6140→0.6257→0.6286 (A2–A4), loam
- `7bce912` 2026-09-23 16:52:16 -0400 — drivers: copy pf_logs.py with the deck
- `85282ec` 2026-09-23 16:33:37 -0400 — G0: runoff metered with ParFlow's own overlandsum (identity to 0.01 %; Manning +4 % at 19 mm ponds), tol 1e-5 


---

## 10. Codex critical review — 2026-09-25

**Review complete; changes requested before an unqualified gate call.** The corrected experiments
support the narrow scientific result: ParFlow can produce the measured, vertically stable runoff
partition on this dry, featureless, kinematic hillslope at both tested horizontal grids. The reported
fractions reproduce, all 192 case tests pass, and the reused storms are bit-identical to their sources.
I do not recommend repeating the matrix or reviving package B on this evidence.

The gate implementation and its description need repair. Exceptions for the fine-grid two-rung test
and sand null are applied without cell/grid context, so incomplete unrelated matrices can pass.
The planned two-rung stage-2 matrix also conflicts with the written three-rung pass criteria; accept
that as an explicit amendment, not as proof that the original criteria were unchanged. The fine-grid
clay result passes both meters, but its small edge reversal is below their discrepancy and should not
be interpreted physically. Keep both meters; do not promote identity alone after seeing the answer.

Before transferring this result to W3/W4, make run identity/resume reliable, correct the solver-policy
claims, and distinguish this kinematic partition test from the unresolved routing/coupling gate.
Runtime estimates also need correction: 10.5 hours is the worst measured event cost, equivalent to
17.5 hours per storm-day for that 0.6-day storm, including recession cost. Acre scaling remains an
assumption. A cheap sand balance/tolerance probe is the best first follow-up diagnostic; expensive
clay reruns should answer a preregistered precision question rather than repeat the whole matrix.

The preceding handoff is preserved as Claude's original claim. This review does not change the
experiment code, registration, or plan and does not launch the deferred work. Paths in the structured
review are relative to `technologies/infiltration-runoff-model/`, unless absolute. Line references
refer to the reviewed commit. Priorities: P1 = resolve before the affected gate/transfer claim;
P2 = correct or qualify before reuse/further inference; P3 = audit-record cleanup. These are review
recommendations, not newly imposed numerical pass criteria.

### 10.1 Machine-readable review

```json
{
  "schema_version": "g0-stage2-review/v1",
  "review_date": "2026-09-25",
  "reviewer": "Codex",
  "reviewed_commit": "4b3df4091e2a2ff38046bb73581f57b224491df6",
  "scope": "G0 corrected stages 1 and 2, current evaluator/drivers, registration and plan consequences; W0 not independently re-audited",
  "review_status": "complete_changes_requested",
  "recommendation": {
    "scientific_partition_result": "supported_with_qualifications",
    "formal_unqualified_gate_call": "withhold_until_evaluator_and_registration_are_reconciled",
    "current_matrix_rerun": "not_recommended",
    "integrated_dense_host": "not_validated_by_G0",
    "proposed_next_work": [
      "G0-S2-01",
      "G0-S2-02",
      "G0-S2-09",
      "G0-S2-03",
      "G0-S2-04",
      "G0-S2-05",
      "G0-S2-06",
      "G0-S2-07",
      "G0-S2-08"
    ]
  },
  "verification": {
    "case_suite": "192 passed in 0.12 s",
    "commands": [
      "cd technologies/infiltration-runoff-model/parflow/cases && ../../.venv/bin/python -m pytest -q",
      "cd technologies/infiltration-runoff-model/parflow/cases && ../../.venv/bin/python g0_report.py --root /Users/arik/parflow-runs/g0/summaries"
    ],
    "summary_count": 30,
    "stage1_summary_count": 18,
    "stage2_summary_count": 12,
    "complete_summary_count": 24,
    "stalled_summary_count": 6,
    "unenumerated_summary_count": 0,
    "independent_arithmetic": "Summed saved overlandsum; recomputed rain minus theta-weighted layer storage change minus positive top-pressure pond storage. Reproduces reported fractions to printed precision.",
    "reused_storm_prefixes": "All 3 equal their source summaries exactly for times, press, theta and overlandsum.",
    "stale_pressure_dumps": 0,
    "completed_phase_final_kinsol_return_codes": [
      1
    ],
    "completed_mf9_max_consecutive_failed_solves": 2,
    "limitations": [
      "No new ParFlow simulations or performance benchmarks launched.",
      "Checked summary arrays, run stamps, pressure-dump freshness and solver logs; did not reload every raw PFB field.",
      "The physical cause of fine-grid books discrepancies remains unresolved.",
      "mtime corroborates local chronology but is not tamper-proof provenance.",
      "An adjacent-rung difference is the registered operational criterion, not a proof of error to an exact solution."
    ]
  },
  "upheld_claims": [
    "Boundary closure and phase-stamp changes repair the earlier admission problems for the present counted matrix.",
    "Stage-1 three-rung ladders pass on both meters under the disclosed null/A4 amendments.",
    "Stage-2 clay and loam_int A2-A4 ladders pass on both meters; loam_ref A2-A3 meets the one-point difference threshold.",
    "Matching-grid A3 effects in the three runoff-producing cells are at most about 0.22 pp on the edge meter; the broad less-than-2-pp finding is supported.",
    "A4 registration precedes the corrected clay A2 result; storm reuse is genuine in this data.",
    "No wholesale rerun or return to package B is justified by the current evidence."
  ],
  "findings": [
    {
      "id": "G0-S2-01",
      "priority": "P1",
      "category": "evaluator",
      "status": "open",
      "title": "Stage-specific exceptions can pass missing data from any cell or grid",
      "locations": [
        "parflow/cases/g0_report.py:119",
        "parflow/cases/g0_report.py:185",
        "parflow/cases/test_g0_report.py:132"
      ],
      "evidence": [
        "evaluate has no cell, DX, expected-rung set, or null designation argument.",
        "Executed counterexamples: evaluate({\"A1\": 0.009}) and evaluate({\"A4\": -0.009}) both PASS as a null; evaluate({\"A2\": 0.4, \"A3\": 0.405}) passes regardless of whether this is stage 1.",
        "The null branch accepts any single A rung with |f| <= 0.01 and prints f = 0 even when f is nonzero.",
        "The A4 branch also accepts A1=0.10,A2=0.12,A3=0.15,A4=0.155, despite the original A3 increment increasing; it does not enforce the registered extension trigger."
      ],
      "consequence": "An absent, stalled, or inadmissible required rung can silently become PASS. This is a real implementation defect; the current complete stage-1 matrix does not rely on it.",
      "requested_change": "Pass explicit cell/DX/expected-rung policy and approved deviations into evaluation. Restrict the single-rung null to sand_int at DX=0.25 with A3. Require three admitted rungs at DX=1. Report NULL_CONTROL separately from convergence. Enforce the applicable A4 trigger, including the distinct stage-2 rule in deviation 14.",
      "acceptance_checks": [
        "The counterexamples fail outside their explicit permitted contexts.",
        "Missing or excluded stage-1 A1 cannot yield a two-rung PASS.",
        "A sand edge fraction of 0.009 is not reported as exact zero; null edge tolerance and identity/books tolerance are separate.",
        "Emit the selected realization IDs and per-criterion statuses, including NOT_EVALUABLE."
      ]
    },
    {
      "id": "G0-S2-02",
      "priority": "P1",
      "category": "registration",
      "status": "open",
      "title": "The blanket registered PASS conceals a contradiction between the run matrix and the pass criteria",
      "locations": [
        "docs/plans/2026-09-23-G0-host-skin-gate-prereg.md:20",
        "docs/plans/2026-09-23-G0-host-skin-gate-prereg.md:48",
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:188"
      ],
      "evidence": [
        "Preregistration section 2 schedules only A2/A3 for the informative stage-2 cells and A3 for sand.",
        "Section 4 nevertheless requires three completed rungs and decreasing increments per cell per DX, and defines G0 PASS using criteria 1-4 at both DX.",
        "Fine-grid loam_ref has two admitted rungs: edge increment 0.828964 pp and identity increment 0.814457 pp. Its three-rung trend is not evaluated.",
        "The single-rung null rule was implemented after the result; deviation 1 originally addressed two small increments, not a single-rung criterion."
      ],
      "consequence": "The two-rung interpretation is scientifically reasonable given the planned matrix and the 1 m ladder, but is an interpretation/amendment, not literal satisfaction of unchanged section 4.",
      "requested_change": "Record an explicit retrospective reconciliation: stage 1 establishes the trend; stage 2 tests the registered fine-rung difference and DX sensitivity; sand is a null control. Keep the original criteria visible and distinguish original, amended, and not-evaluable verdicts. If literal three-rung compliance at each DX is required, preregister a loam_ref A4 confirmation and evaluate A2-A4.",
      "acceptance_checks": [
        "One coherent policy appears in the preregistration, evaluator, record and plan.",
        "No claim that all original criteria passed unchanged.",
        "No expensive loam rerun is required merely to conceal a documentation contradiction; an explicit amendment is the preferred resolution."
      ]
    },
    {
      "id": "G0-S2-03",
      "priority": "P2",
      "category": "provenance",
      "status": "open",
      "title": "Substep retries still collide, and resume treats any summary as completed",
      "locations": [
        "parflow/cases/g0_report.py:69",
        "parflow/cases/run_g0_local.py:59",
        "parflow/cases/run_g0_local.py:73",
        "parflow/cases/feature_trench_tiltedv.py:648",
        "parflow/cases/feature_trench_tiltedv.py:718"
      ],
      "evidence": [
        "Executed: tag_for(clay_ref,A3,1.0,substeps=5) == tag_for(clay_ref,A3,1.0,substeps=20).",
        "The driver returns skip (done) solely because a summary exists, before checking completion or requested settings.",
        "storm_source has no substeps parameter; reuse validates tag equality after removing recession suffixes, not a full storm configuration.",
        "The three existing reused storm prefixes are bit-identical to their source summaries for times, pressure, theta and overlandsum. No present splice was found."
      ],
      "consequence": "A future ss5-to-ss20 retry can silently skip a stalled result, while a reused storm can be described with the requested rather than actual storm substeps. Cleaning prevents stale frames but does not make realizations unique.",
      "requested_change": "Use immutable attempt IDs or a canonical configuration hash covering all storm settings, profiles, executable/deck revision and topology. Validate completion and configuration before resume. Preserve source attempts and record their hashes; derive inherited storm metadata from the actual source. Clear inherited PF_* controls before applying an explicit run configuration.",
      "acceptance_checks": [
        "A stalled ss5 summary does not prevent an ss20 attempt.",
        "Requested/source storm substep mismatch is rejected or explicitly represented as inherited metadata.",
        "Two attempts cannot overwrite a storm referenced by a completed recession summary.",
        "Existing evidence is retained and migration does not invalidate its original tags."
      ]
    },
    {
      "id": "G0-S2-04",
      "priority": "P2",
      "category": "solver_inference",
      "status": "open",
      "title": "The failure-budget explanation overstates what the new experiments demonstrated",
      "locations": [
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:259",
        "docs/plans/2026-09-23-G0-host-skin-gate-prereg.md:164",
        "validation/sanity/G0_stage2_review_handoff__2026-09-24.md:117"
      ],
      "evidence": [
        "Parsed every numeric KINSol return value, treating 1 and 2 as success per the installed KINSOL wrapper. Every completed mf9 phase has at most two consecutive failed solves before success: none used the additional budget beyond the default three-attempt limit.",
        "Completed recessions do include unsuccessful attempts: clay A3 at DX=0.25 has 16 (14 code 3 and 2 code 8); loam_ref A2 and A3 recss20 each have one.",
        "Some return code 7 failures have no ---KINSOL_* label. Counting only named labels misses failures.",
        "The Richards source retries at smaller dt, aborts at max_failures, then continues through logging; a larger budget can allow a trajectory that the default would never complete."
      ],
      "consequence": "The source mechanism is supported. Claims that every completed recession has only successes, that mf9 rescued these runs, or that completion proves unused budget in general are unsupported or false.",
      "requested_change": "State the narrower observed result: all completed mf9 runs stayed within the original failure allowance; smaller recession initial steps rescued the loam runs. Treat mf9 as an available retry policy, not a demonstrated cure. Assess any future rescue using retry counts, time-step history, books and answer sensitivity.",
      "acceptance_checks": [
        "Record return-code counts, longest failed sequence and whether extra budget was actually used.",
        "Remove unconditional claims that retry/tolerance levers never affect the computed answer.",
        "Do not infer a mechanism for every historical stall from this matrix."
      ]
    },
    {
      "id": "G0-S2-05",
      "priority": "P2",
      "category": "completion_guard",
      "status": "open",
      "title": "A last step-table timestamp is not proof that the final solve was accepted",
      "locations": [
        "parflow/cases/pf_logs.py:11",
        "parflow/cases/pf_logs.py:64",
        "parflow/cases/feature_trench_tiltedv.py:772"
      ],
      "evidence": [
        "The failed fine-grid loam A2 recession has a final table timestamp 0.000975 d but zero successful KINSOL returns: codes 8,8,4. The record calls this one accepted step.",
        "The Richards driver logs a step even after exhausting its convergence-failure budget (installed solver_richards.c:3387-3406 and :4575-4601).",
        "All phases in the 24 completed summaries audited here finish with return code 1; this defect does not disqualify a counted run in this matrix."
      ],
      "consequence": "The helper documentation overstates accepted progress, and timestamp-only phase_complete is an incomplete reusable validity guard.",
      "requested_change": "Require a successful final nonlinear solve, the requested phase boundary and expected output files, and reject explicit solver aborts. Store attempted time separately from last accepted time; avoid identifying reconstructed dump times as accepted solver progress.",
      "acceptance_checks": [
        "A terminal-failure fixture cannot be admitted just because its table time is at/within the completion tolerance.",
        "A complete phase with recovered intermediate failures remains admissible.",
        "The loam stalled-recession description no longer claims a successful step."
      ]
    },
    {
      "id": "G0-S2-06",
      "priority": "P2",
      "category": "numerical_uncertainty",
      "status": "open",
      "title": "Fine-grid books limit precision claims, but do not overturn the measured one-point convergence result",
      "locations": [
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:176",
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:207",
        "parflow/cases/g0_report.py:98"
      ],
      "evidence": [
        "At DX=0.25, clay A3 edge/identity = 0.62675432/0.62633498; A4 = 0.62636386/0.62939110. The edge change is -0.039046 pp, identity +0.305612 pp; A4 books = 0.302724 pp.",
        "The largest cross-meter A3-to-A4 difference is only 0.305612 pp, still below the registered 1 pp bound. Both registered meters pass; selecting identity alone is unnecessary.",
        "Sand books grow from 0.010010 pp at DX=1 to 0.464303 pp at DX=0.25 despite zero edge runoff (about 0.724 m3 apparent excess water). Calling this water-content noise does not identify its cause.",
        "The <=0.003 pp tolerance comparison is a 1 m storm-end check, not a paired tolerance study at DX=0.25 or at full t_end.",
        "g0_report falls back to Manning if overlandsum is absent OR all zero; the deck substitutes zero for missing overlandsum files. The existing sand fields are zero, but the policy cannot distinguish a valid zero meter from a missing meter."
      ],
      "consequence": "Broad partition agreement is supported. The sign of the tiny clay edge reversal and sub-0.3 pp DX effects should not be given physical meaning, and the fine-grid tolerance invariance claim is unmeasured.",
      "requested_change": "Retain both meters and the 1% admission rule. Label the books discrepancy unexplained until localized. Start with the cheap sand null: audit full storage/boundary terms and a preregistered tighter-tolerance/time-step comparison. If precise clay sensitivity matters, compare a matching fine-grid clay rung at both tolerances. Treat a missing required solver meter as invalid and preserve genuine zero arrays.",
      "acceptance_checks": [
        "No switch to whichever meter makes a preferred conclusion.",
        "A tolerance study specifies its own answer/books target before new results.",
        "Missing meter and valid-zero meter are distinct states.",
        "The current clay result is described as passing the measured refinement criterion with unresolved meter discrepancy, not as precision convergence to 0.04 pp."
      ]
    },
    {
      "id": "G0-S2-07",
      "priority": "P1",
      "category": "scope",
      "status": "open",
      "title": "G0 supports the featureless kinematic partition, not the proposed complete dense-network host",
      "locations": [
        "parflow/cases/feature_trench_tiltedv.py:473",
        "docs/plans/2026-09-23-represented-network-plan.md:123",
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:282"
      ],
      "evidence": [
        "Every G0 deck uses OverlandFlow, PF_FEATURE=0, a dry uniform antecedent, no-flow subsurface boundaries, 1040 m2 and one storm plus recession.",
        "The plan still specifies OverlandDiffusive; its W3 log proposes a kinematic-plus-sidecar spill alternative and records unresolved diffusive perimeter leakage.",
        "The record concludes dense host mode may proceed with the same skin; that inference exceeds the routing, boundary, antecedent and coupling conditions tested."
      ],
      "consequence": "Numerical host-partition feasibility is established for this construction. Sump routing, chunked exchange, seasons and acre-scale dense-network performance remain separate gates.",
      "requested_change": "Scope the G0 acceptance explicitly. Resolve and preregister the intended routing/spill construction in W3; verify conservation and partition on that construction before transferring the G0 result to the integrated host. Keep A3 as the tested working candidate, with A4 as its refinement comparator, not a universal soil-independent guarantee.",
      "acceptance_checks": [
        "Plan, G0 consequences and next-stage preregistration agree on the routing model.",
        "No W4/V1c/sump implementation is authorized by this review alone.",
        "A routing or coupling change has its own measured acceptance check."
      ]
    },
    {
      "id": "G0-S2-08",
      "priority": "P2",
      "category": "runtime",
      "status": "open",
      "title": "Runtime conclusions mix per-event and per-storm-day units and extrapolate unmeasured scaling",
      "locations": [
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:282",
        "validation/sanity/G0_stage2_review_handoff__2026-09-24.md:150"
      ],
      "evidence": [
        "Clay A2 takes 37798.5 s = 10.4996 h for a 0.6 d storm plus 0.3 d recession: 17.4993 h per storm-day when the full run cost is normalized to storm duration.",
        "For the proposed A3 skin, fine-grid clay takes 25597.5 s (7.1104 h/event, 11.8507 h/storm-day); loam_ref requires 20767 s plus 58.1 s for its successful recession (about 5.785 h/event).",
        "The 0.8-10.5 h figures are event costs, not normalized storm-day costs. The acre estimate assumes linear scaling by area; neither that scaling nor chunk overhead was measured here.",
        "Clay A4 is faster than A3 at different tolerances. Its storm has 418 successful solves versus 752 for A3; this is not a controlled mesh-only runtime comparison."
      ],
      "consequence": "Dense mode feasibility and W5 budgets should not be chosen from the current mislabeled 3-40 h per storm-day projection.",
      "requested_change": "Publish event seconds, storm duration, recession duration, MPI ranks, machine load, and whether a storm was reused. Derive normalized units explicitly. Include source-storm cost in reuse totals, and retries separately. Mark area/coupling extrapolations as assumptions; benchmark the chosen A3/routing/chunk configuration before season or acre-scale commitments.",
      "acceptance_checks": [
        "10.5 h/event is not relabeled 10.5 h/storm-day.",
        "A3 operational estimates do not mix A2/A4 extrema without explanation.",
        "Quiet-machine timing and scale tests are planned as performance work, not new partition evidence."
      ]
    },
    {
      "id": "G0-S2-09",
      "priority": "P3",
      "category": "audit_record",
      "status": "open",
      "title": "Retain the audit trail and correct small reproducibility claims",
      "locations": [
        "validation/sanity/G0_host_skin_gate__2026-09-23.md:49",
        "docs/plans/2026-09-23-represented-network-plan.md:452",
        "parflow/cases/g0_report.py:178"
      ],
      "evidence": [
        "The current folder contains 30 summaries: 18 at 1 m and 12 at 0.25 m; 24 complete and 6 stalled. The stage-1 record/plan says 17.",
        "All 30 summaries are enumerated once by the current evaluator; no clay tag-alias loss or double count was found.",
        "Lowest-books selection chooses the SMG/PFMG clay A2 duplicate at 1 m (books 0.032308 pp versus 0.032528 pp), whereas the provenance table labels the PFMG realization counted. Edge difference is only 0.000433 pp.",
        "A4 was committed at 2026-09-23 16:33:37 -0400 (85282ec); the clay A2 summary/log mtimes are 16:53:45/46. The clay timing claim holds; the prose timestamp 16:40 should be reconciled. The loam-driven extension remains an adaptive amendment, not an original prediction.",
        "The case suite is 192 passed, not the handoff section 5 value of 191."
      ],
      "consequence": "These do not change a numerical verdict, but the selected realization and the adaptation history should be exactly reproducible.",
      "requested_change": "Correct counts/timestamps; identify the selected realization by immutable ID and record all admissible alternatives and their spread. Freeze the selection rule prospectively. Keep the pre-review void labels and distinguish original predictions from adaptive A4 evidence.",
      "acceptance_checks": [
        "Record provenance matches the actual selected A2 realization.",
        "A rerun of the report accounts for the full input inventory.",
        "The small discrepancies are fixed without rewriting the historical original claims."
      ]
    }
  ],
  "source_references": [
    {
      "description": "ParFlow v3.15.0 failure loop, step logging and interval overland-sum reset; also inspected installed source",
      "url": "https://github.com/parflow/parflow/blob/v3.15.0/pfsimulator/parflow_lib/solver_richards.c"
    },
    {
      "description": "Installed KINSOL success mapping: return codes 1 and 2",
      "path": "/Users/arik/parflow/src/pfsimulator/parflow_lib/kinsol_nonlin_solver.c:442"
    }
  ]
}
```

### 10.2 Audited summary inventory

Root: `/Users/arik/parflow-runs/g0/summaries/`. SHA-256 values identify the exact local files reviewed.
Fractions for stalled summaries are diagnostic only and are excluded from the gate. This inventory
records the independent arithmetic, not a replacement selection policy.

```json
[
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_dzA1_h3_g26x40x24.npz", "sha256": "a9535e06d0186f4f42670815b11d1f4bb30e2ab4997fb05f33bf71a5142430f7", "complete": false, "f_edge": 0.5121933416, "f_identity": 0.6122796061},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_dzA2_pcSMG_recPFMG_h3_g26x40x24.npz", "sha256": "7c70c01ef84c8cc4d6f9833b461ba853855a068001d63789f29c41ab8c9e9e99", "complete": false, "f_edge": 0.4043019215, "f_identity": 0.7043744287},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_dzA3_h3_g26x40x24.npz", "sha256": "f2ec0a37b964956589825813b1c0a1d4fdc1e269b1b558cd499b252bbcd73844", "complete": true, "f_edge": 0.6257259041, "f_identity": 0.6257703892},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_dzA3_mf9_h3_g104x160x24.npz", "sha256": "a947ab4ef91d5e42b4c73cd3d08986ed9db7a217345bd7523580ef7906ad029c", "complete": true, "f_edge": 0.6267543187, "f_identity": 0.6263349769},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA1_h3_g26x40x24.npz", "sha256": "c02e544bb1ce15c0d3075894745bbdc4f02c10e387578099f545afdced0f22a9", "complete": true, "f_edge": 0.5822205815, "f_identity": 0.5818110246},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_h3_g26x40x24.npz", "sha256": "cc3b06de87474ccc9907edb9cded9844db42a61a7e0142635bf2be03ef8e7dda", "complete": true, "f_edge": 0.6140283688, "f_identity": 0.6137030896},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_mf9_h3_g104x160x24.npz", "sha256": "4a84e184dabfa22088665dabe9a2c27f2f2b1f84a325c20b260f199694430554", "complete": true, "f_edge": 0.6116024827, "f_identity": 0.6141484031},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA2_pcSMG_recPFMG_h3_g26x40x24.npz", "sha256": "0186055fd886732b77f384f97b150814e9d99c467c48509c6d7459689b4696e8", "complete": true, "f_edge": 0.6140240401, "f_identity": 0.6137009639},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA3_h3_g26x40x24.npz", "sha256": "ddc6c273aa4d8e529a42a3b4b4a90d91ad68bb2e0eba3bff86f6b94e096c0d1b", "complete": false, "f_edge": 0.6233610762, "f_identity": 0.6234140285},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA4_h3_g26x40x24.npz", "sha256": "69d6a11cdc75b2b7429bf8d4bf1b2692d08056c4221a205ad537480b938a6c5f", "complete": true, "f_edge": 0.628648663, "f_identity": 0.6284223309},
  {"summary": "trench_clay_base_nogw_ic-150_sd0.6_tol1e-5_dzA4_mf9_h3_g104x160x24.npz", "sha256": "2f9c398b83b79ba1b21489f66db38ddce919e313c322705728c8b011ef999022", "complete": true, "f_edge": 0.6263638636, "f_identity": 0.6293911016},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA1_h3_g26x40x24.npz", "sha256": "884a5927197d7aa8fadf1444ccbc73307ba1d99ca233f7db9b376a29522d1dae", "complete": true, "f_edge": 0.4561262052, "f_identity": 0.4561379403},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA2_h3_g26x40x24.npz", "sha256": "092e00bc2c7eb47d900a41903c11e64408c519d340face4c1a48edbccbffcc82", "complete": true, "f_edge": 0.5098387072, "f_identity": 0.5098175076},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA2_recss20_mf9_h3_g104x160x24.npz", "sha256": "a6dd4359174dc201cecfc0cd0e70704d21319fbf287a962b1d7569366602f2e0", "complete": true, "f_edge": 0.5116044467, "f_identity": 0.5102320433},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA3_h3_g26x40x24.npz", "sha256": "76c6f18e495cb9c206013b7c40cfefcf9ad51017f794abe21d7856bcd19a5cd7", "complete": true, "f_edge": 0.5294864127, "f_identity": 0.529480733},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA3_recss20_mf9_h3_g104x160x24.npz", "sha256": "0628798626a8af8f3f4cd2b4e7d1f0b4b7645bb0af914e3ccdbe49e82c8ed13d", "complete": true, "f_edge": 0.5316877754, "f_identity": 0.5303330263},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA4_h3_g26x40x24.npz", "sha256": "b8047603166473834ce7548f5eed5e7b9f206780f20e381cd8e601747b8479f5", "complete": true, "f_edge": 0.5346335876, "f_identity": 0.5346186052},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.15_rr1_dzA4_recss20_mf9_h3_g104x160x24.npz", "sha256": "dc61769350fe7b9e07ad70a51b6fda9d31d9ed165d27e2bbee698bb32f4d4ad8", "complete": true, "f_edge": 0.536663099, "f_identity": 0.5354432651},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA1_h3_g26x40x24.npz", "sha256": "a6b9e2ae4ec9656c254fc19c9d449fa294d1fb9c7133c25a4e58a96030bc9dea", "complete": true, "f_edge": 0.3627485923, "f_identity": 0.3627864747},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA2_h3_g104x160x24.npz", "sha256": "efd7ac36867c8ca4c4038b2dc3f9db004fac2b31b76827f91f26a5cb8c9db10d", "complete": false, "f_edge": 0.3848222969, "f_identity": 0.3839952672},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA2_h3_g26x40x24.npz", "sha256": "e47cc8cbbaab733aecbd49750b379fdfb406e139b5763847fffe5306a77d3f67", "complete": true, "f_edge": 0.3854382637, "f_identity": 0.3854773148},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA2_recSMG_h3_g104x160x24.npz", "sha256": "b164e58f9fba0c692e5448be2d198be1992a081db6c0d15a8b0ef7a2c1e35c25", "complete": false, "f_edge": 0.3848222969, "f_identity": 0.3839952672},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA2_recss20_h3_g104x160x24.npz", "sha256": "32b47ea506163460ed7b3268c1b3173fb619826c7e4c9b51759a66df81853f6c", "complete": true, "f_edge": 0.385946776, "f_identity": 0.3843416191},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA3_h3_g104x160x24.npz", "sha256": "601809fab049dced9845a595e56a15fca612db8c60f648b4eb071a387258ae4e", "complete": false, "f_edge": 0.3931112851, "f_identity": 0.3921732911},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA3_h3_g26x40x24.npz", "sha256": "23985e75197f88af05d3648f63666edc27722b29fb6d3cdf3d0aa1252345c3ff", "complete": true, "f_edge": 0.3931003167, "f_identity": 0.393136575},
  {"summary": "trench_loam_base_nogw_ic-150_sd0.6_dzA3_recss20_h3_g104x160x24.npz", "sha256": "d281f0bd8345205bb58b643a643a66ca1ef2f85e1355441fb01895e50122bba4", "complete": true, "f_edge": 0.3942364219, "f_identity": 0.3924861947},
  {"summary": "trench_sand_base_nogw_ic-150_sd0.15_rr1_dzA1_h3_g26x40x24.npz", "sha256": "0036a716af44389588b15d33dced75fc232f8550573a9a397c0dfa8633c3f583", "complete": true, "f_edge": 0.0, "f_identity": -0.0001536186},
  {"summary": "trench_sand_base_nogw_ic-150_sd0.15_rr1_dzA2_h3_g26x40x24.npz", "sha256": "b6214081daf36315f23d539d95c6bc88c98504d12d70c26a80497c448c0310a8", "complete": true, "f_edge": 0.0, "f_identity": -0.0001235702},
  {"summary": "trench_sand_base_nogw_ic-150_sd0.15_rr1_dzA3_h3_g104x160x24.npz", "sha256": "6c35feecc05e08e2be721903d6121483c13bc087e528f0752152f71e09328096", "complete": true, "f_edge": 0.0, "f_identity": -0.0046430273},
  {"summary": "trench_sand_base_nogw_ic-150_sd0.15_rr1_dzA3_h3_g26x40x24.npz", "sha256": "5cc1a78008627a97ff1ec73d14678e38a37220d788e5b0d853a3455ab57bbf57", "complete": true, "f_edge": 0.0, "f_identity": -0.0001000961}
]
```

### 10.3 Reproducing the targeted logic checks

From `parflow/cases` with the project Python, import `g0_report as g` and evaluate the four dictionaries
in G0-S2-01. All currently return `True`; the repaired evaluator must require the appropriate context.
Compare `g.tag_for("clay_ref", "A3", 1.0, substeps=5)` and the same call with `substeps=20`; they
currently collide. For the independent fractions in the inventory, use:

```python
rain = rate * storm_dur * L * W
water = (theta * (dx * dy * dz * dz_scale)[None, :, None, None]).sum(axis=(1, 2, 3))
pond = maximum(press[:, -1], 0).sum(axis=(1, 2)) * dx * dy
f_edge = overlandsum.sum() / rain
f_identity = (rain - (water[-1] - water[0]) - (pond[-1] - pond[0])) / rain
```

For retry counts, read every numeric `KINSol return value`, not just the named `---KINSOL_*` lines;
codes 1 and 2 are success in this installed build. Count consecutive other codes between successes.
The source's failure loop and subsequent logging explain why a terminal table row can describe a
failed attempt: [ParFlow v3.15.0 Richards driver](https://github.com/parflow/parflow/blob/v3.15.0/pfsimulator/parflow_lib/solver_richards.c).
The interval `overlandsum` is reset after each output, consistent with summing its saved frames.


---

## 11. Response to the review (Claude, 2026-09-25) — finding → resolution → where

All nine findings upheld on re-check (every executable claim reproduced: the four evaluator
counterexamples, the ss5/ss20 tag collision, the 30-summary inventory, the KINSOL return-code counts, the
zero-accepted-step recession, the kinematic routing key). Fixes in `8a13bdb`; records updated in the
following commit. Full resolution table: record `G0_host_skin_gate__2026-09-23.md` §8.

| Finding | Resolution | Where |
|---|---|---|
| G0-S2-01 | context-aware `evaluate(fracs, cell, dx, meter)`; registered sets; null-control verdict; A4 trigger; per-criterion statuses; realization IDs; counterexamples tested | `parflow/cases/g0_report.py`, `test_g0_report.py` |
| G0-S2-02 | prereg §7.17 explicit amendment (stage 1 trend / stage 2 fine-rung + DX / sand null control); single-rung rule withdrawn; no loam A4 rerun | prereg §7.17; record §1, §5 |
| G0-S2-03 | `_ss<n>` tag (opt-in `PF_TAG_SUBSTEPS`), config string + deck hash + procs + inherited `storm_substeps` in the summary; driver resume rule (done / stalled → archive / mismatch → refuse; referenced-storm guard); deck refuses a source substeps mismatch | deck, `run_feature_sweep.tag_for`, `run_g0_local.py`, tests |
| G0-S2-04 | prereg §7.16 correction; record §6.8 rewritten; per-phase KINSOL counts saved; numeric return codes | prereg, record, `pf_logs.kinsol_summary`, deck |
| G0-S2-05 | `phase_complete` = table time AND final KINSOL success; `accepted` vs `reached`; deck stamps with it; "one accepted step" → zero | `pf_logs.py`, deck, prereg §7.15 correction, record §5 |
| G0-S2-06 | both meters kept; missing-vs-zero meter state; §7.18 probe: tol 1e-7 → 0.02 % (21×), ss20 → 0.44 %: books = solver mass-balance error at fixed absolute tolerance; sub-books differences not interpreted | prereg §7.18; record §5, §8 |
| G0-S2-07 | PASS scoped to the kinematic featureless partition; routing = Arik's decision; partition check on that routing registered as the transfer condition; no W4/V1c/sump work authorized | record §1, §7; prereg §7.17; plan §12 |
| G0-S2-08 | runtime table (event s, durations, ranks, reuse; derived per-day columns); "3–40 h per acre storm-day" withdrawn; area scaling = assumption | record §7; `g0_report.py --runtime` |
| G0-S2-09 | 18 / 192 / 16:33:37 corrected with the originals kept; selection rule frozen (fewest levers, then books) | record §1, §2; plan §12; this file §5 |

Pointer that does not resolve: `test_g0_report.py:132` (115 lines at `4b3df40`). Suite after the fixes:
201 passed. Open for Arik: the routing model (W3 keys record §3.3), dense vs sparse mode, and the gate call.
