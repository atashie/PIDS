# G0 host-skin gate — review handoff for the Codex pass (2026-09-24/25) — FINAL: stages 1 and 2 landed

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
rule). Suite: 191 passed (`parflow/cases`).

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
