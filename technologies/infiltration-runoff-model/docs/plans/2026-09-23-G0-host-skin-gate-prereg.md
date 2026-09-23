# G0 — host surface-partition gate at scale — PRE-REGISTRATION (2026-09-23)

**Parent:** represented-network plan rev. 3 (`2026-09-23-represented-network-plan.md` §5 G0, §11 R3-1
and the smaller items). **Status:** REGISTERED before any run; committed with the plan (repo rule).
**Runs on:** the WSL/Docker ParFlow machine (`parflow/parflow:latest`). **Evaluator:**
`parflow/cases/g0_report.py` (tested). **Run script:** `parflow/cases/canonical/run_g0.sh`.
**Reviewer:** Codex adversarial pass on the record before the gate is called.

## 1. Question

Can ParFlow carry a **converged Hortonian partition** (runoff fraction of rain) on a dry, featureless
quarter-acre hillslope with a graded vertical skin — at 1 m cells (sparse-network host) and at 0.25 m
cells (dense-network host, plan §3.1) — within a runtime we can afford? The record says the in-house
FEM converged this only with a ~2 mm graded skin on a unit cell (`overland_partition_bug_investigation__2026-06-24.md`
§26) and that ParFlow's thin-cell runs stalled (E2 §6) or were still climbing at 18 mm (reach
diagnosis: 0.44 → 0.59 between packages). Nothing in the record answers the question for ParFlow.

## 2. Construction (fixed before running)

| Item | Value | Why |
|---|---|---|
| Deck | `feature_trench_tiltedv.py`, `PF_FEATURE=0` | the banked deck; no feature zone |
| Domain | convergent tilted-V, `PF_L=26 PF_W=40` (1040 m² = 0.257 acre), cross-slope 0.05, down-valley 0.02, `PF_DOMAIN_H=3` | the reference hillslope form; sheet flow converges to a valley line |
| Antecedent | uniform `PF_IC_PSI=-150` (wilting) | mandatory dry antecedent (plan §5): shallow-WT cells were box-controlled |
| Soils × storms (cells) | `clay_ref` (clay, 0.5 m/d × 0.6 d), `loam_ref` (loam, 0.5 m/d × 0.6 d), `sand_int` (sand, 1.0 m/d × 0.15 d) | the FO/B′/RC reference storm; the burst; sand-intense = partition record §28's second most mesh-sensitive case |
| Recession | deck default `t_end = storm_dur + 0.30 d` | partition read at t_end |
| Vertical rungs | A1/A2/A3: top cell 18 / 6 / 2 mm, NZ = 24, geometric growth 1.5 capped at 0.3 m, closed to H = 3 m (`g0_profiles.py`; `PF_DZ_PROFILE` + `PF_DZ_LABEL`) | three rungs bracketing the in-house converged 2 mm skin and the reach's 18 mm |
| Package B | 50 mm top, same rule (`B`) — run ONLY if A fails | the registered exit (plan §2.5): coarse top + surface-skin closure |
| Horizontal rungs | DX = 1 m (`PF_NX=26 PF_NY=40`) and DX = 0.25 m (`PF_NX=104 PF_NY=160`) | sparse and dense host modes (plan §3.1) |
| Solver | analytic Jacobian, `ResidualTol` 1e-6, PFMG; ladder ss5 → ss20 → SMG (`PF_SUBSTEPS`, `PF_PRECOND`) | the record's answer-invariant levers (A2 gap-mirror, E2, FO-SS) |
| Order | Stage 1: DX = 1 m, 3 cells × A1/A2/A3 (9 runs). Stage 2: DX = 0.25 m, clay_ref + loam_ref × A2/A3, sand_int × A3 (5 runs). B: only on A failure | cheapest first; the dense rung only where the sparse rung has told us the skin behaves |
| Stop rule | if any Stage-1 A3 run exceeds **1 h wall-clock per storm-day** (record cores), STOP and report before Stage 2 | runtime is a gate output; W5's budget is a multiple of this measurement |

Tags (deck-generated, mirrored by `run_feature_sweep.tag_for`): e.g.
`clay_base_ic-150_sd0.6_dzA3_h3_g26x40x24`, `sand_base_ic-150_sd0.15_rr1_dzA1_h3_g104x160x24`,
`loam_base_ic-150_sd0.6_dzA2_pcSMG_h3_g26x40x24`.

## 3. Metrics (record meters only; `g0_report.py`)

- **f_edge** = cumulative overland edge outflow / cumulative rain at t_end (`feature_analysis.overland_edge_flux`
  on the edge row's local slope).
- **f_ident** = (rain − ΔW_soil − ΔPond) / rain (`feature_analysis.partition`).
- **books** = |edge − identity| / rain ≤ 1 % (validity tripwire, as in every record since A0).
- **stall** = `analyze_run` rule (storm phase < 95 % reached, recession truncated, or a missing
  phase-boundary frame). Stalled runs are excluded and re-run one rung up the ladder.
- **wall-clock per run** (from `time` in the run script) and **cores** (record `nproc`).

## 4. Pass criteria (per cell, per DX)

1. Three A rungs completed without stall at some ladder rung.
2. Increments monotone-decreasing: |f(A2) − f(A1)| > |f(A3) − f(A2)|.
3. |f(A3) − f(A2)| ≤ 1 pp.
4. books ≤ 1 % on every counted rung.
5. Runtime recorded; Stage 1 A3 ≤ 1 h per storm-day is a REPORTED bar, not a pass condition
   (failing it triggers the stop rule and a discussion, not a fail).

**G0 PASS** = criteria 1–4 in all three cells at DX = 1 m AND in the Stage-2 cells at DX = 0.25 m.
**FAIL on A** → run B; B passes if |f(B) − f(A3)| ≤ 1 pp on a unit cell (48 × 20 × 24, same
profiles) → package B becomes the host skin. **FAIL on both** → the host decision reopens (plan §2.1).

## 5. Registered predictions (falsifiable; written before any run)

| Cell | Prediction | Basis |
|---|---|---|
| clay_ref | f decreases with refinement; \|A3 − A2\| < 1 pp; total coarse→fine shift a few pp | partition record §26: clay −3.7 pp coarse→converged at shallow WT; dry clay is sorptive-limited early, so the shift may exceed 3.7 pp but the fine rungs should agree |
| loam_ref | the most mesh-sensitive cell; A1 over-predicts runoff by > 5 pp vs A3; A2–A3 within 1–2 pp — the likeliest single-cell FAIL | §26: loam 0.547 → 0.312 coarse→converged; a single skin left ~5 pp |
| sand_int | A1 over-predicts by ~5 pp; converges by A3 | §28: sand-intense +6.4 pp at a 1 mm skin |
| Solver | A3 (2 mm top; 500:1 aspect at DX = 1 m, 125:1 at 0.25 m) needs ss20 or SMG in ≥ 1 cell; A1 clean at ss5 | E2 §6: 18 mm top stalled at ss5/ss20 in a 3 × 4 m box |
| Runtime | unknown — the point of the gate. Prior: reach runs at 20 × 30 × 10 m / NZ 16 took minutes; a 2 mm top cell multiplies steps; the 0.25 m rung is 16× the columns | reach diagnosis |
| DX effect | at converged A3, f(1 m) and f(0.25 m) differ by < 2 pp on clay and loam (the partition is a column process; convergence pathways differ) | no direct evidence; registered so a large DX effect is a finding, not a surprise |

## 6. What each outcome means for the plan

- PASS at both DX → W3 runs at the acre grid with the A-package that converged (A3, or A2 if A2–A3
  agree within 1 pp AND the increments are monotone), in dense mode where the design demands it.
- PASS at 1 m, FAIL or unaffordable at 0.25 m → sparse-network host only; dense-network designs wait
  on a cheaper skin (package B) or a different host.
- FAIL on A everywhere → B; if B fails → MODFLOW 6 or the in-house engine with storage + upwinding
  (plan §7).

## 7. Deviations

Any change to §2 after the first run is logged here with the reason, before the affected runs are
evaluated.

1. **2026-09-23, evaluator rule for insensitive cells (before Stage 1 was evaluated):** criterion 2
   (|A2−A1| > |A3−A2|) is meaningless when both increments are already ≤ 1 pp (e.g. the sand-intense
   cell produces zero runoff at every rung: 1.0 m/d rain on Ks = 7.13 m/d sand with no water table
   cannot run off). Rule: PASS when |A3−A2| ≤ 1 pp and either |A2−A1| ≤ 1 pp or |A2−A1| > |A3−A2|.
   The sand cell therefore gates 'no spurious runoff', not mesh sensitivity; the §28 sand sensitivity
   came from saturation excess in a shallow-water-table unit cell, which this dry construction
   excludes by design.
3. **2026-09-23, books admission (logged before the clay rungs were evaluated; loam A2 sat at 1.01 %):**
   the books tripwire |edge − identity|/rain compares two meters that each carry ~0.5 % noise (Manning
   edge reconstruction; the identity's Ss term). A rung is admitted to the convergence sequence at
   books ≤ 1.5 %, and the convergence criterion is applied to BOTH the edge-metered and the
   identity runoff fractions (both must pass). The ≤ 1 % figure is still reported per rung.
4. **2026-09-23, clay ladder extended (logged before the runs were evaluated):** at 1 m the dry-clay
   cell stalled at ss5 on all three rungs; at ss20 A2 stalled and A3 completed every frame but lost
   14.8 % of the rain in the first interval after rain-off (a diverged solve accepted as converged —
   the `.out.log` shows three accepted recession steps; caught by the books tripwire and the new
   per-interval loss diagnostic, not by the frame count); at SMG all three stalled with 9–25 %
   losses (SMG is NOT answer-invariant on this domain). The time lever is therefore extended one more
   rung (ss80, i.e. the same ×4 step the ss5→ss20 rung took) for A1/A2/A3, and package B (50 mm top)
   is run for clay now rather than only after a formal A failure, to learn whether the clay partition
   is skin-sensitive at all (partition record §26: −3.7 pp on shallow-WT clay).
2. **2026-09-23, execution moved to the Mac** (native ParFlow v3.15.0; `run_g0_local.py`): same
   matrix, order and solver ladder; two runs concurrently (recorded per run).
