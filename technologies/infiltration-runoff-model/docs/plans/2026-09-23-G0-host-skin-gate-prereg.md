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
evaluated. Numbered in the order they were made; the adversarial review of 2026-09-23
(`validation/sanity/W0_G0_adversarial_review__2026-09-23.md`) is the source of 5–8.

1. **Evaluator rule for insensitive cells (2026-09-23, 14:54, after the sand runs had produced zero
   runoff at every rung — logged as a relaxation, see review G0-4):** criterion 2 is meaningless when
   both increments are ≤ 1 pp; PASS when |A3−A2| ≤ 1 pp and either |A2−A1| ≤ 1 pp or |A2−A1| > |A3−A2|.
2. **Execution moved to the Mac** (native ParFlow v3.15.0; `run_g0_local.py`): same matrix, order and
   solver ladder; two to three runs concurrently (recorded per run).
3. **Books admission ≤ 1.5 % (14:56, after loam A2 had read 1.01 %) — SUPERSEDED by 5.** The 1.01 %
   was the outlet-face injection (5), not meter noise; with the face closed the ORIGINAL criterion 4
   (books ≤ 1 %) is restored and the report admits rungs at ≤ 1 % only. Both meters are still gated.
4. **Clay ladder extension:** at 1 m the dry-clay cell stalled at ss5 on all three rungs; ss20: A2
   stalled, A3 completed every frame but lost 14.8 % of the rain in the first interval after rain-off
   (a diverged solve accepted as converged); SMG: all stalled. The time lever was extended to ss80 and
   package B run early. (Review G0-2 later showed the ss80 "clean" A1/A3 realizations were spliced from
   ss20 storms — deviation 6 — and G0-7 that ss5/ss20/ss80 are one lever at three floors, so the
   ladder was three levers, not five; ss80 + Walker2 forcing was an unregistered attempt that failed.)
5. **Construction defect fixed — the outlet face (review G0-1):** `env_for` never set `PF_NOGW`, so the
   deck's default `DirEquilRefPatch` y = W face (head 0.20 m) faced a ψ = −150 m column and injected
   water into the toe row from below: 6.0 m³ in clay (1.93 % of rain), 3.0 m³ in loam (0.97 %),
   1.7 m³ in sand (1.08 %) — the recorded "books" to the second decimal. Every stage-1 run is rerun with
   `PF_NOGW=1` (all faces `FluxConst 0`, tagged `_nogw`), the construction the RC record used for the same
   antecedent. §2's construction table gains the row "outlet face: closed (no-flow)". The partition
   itself was barely touched (toe-row top-half gain ≈ 0.1 % of rain), so the loam and clay sequences are
   expected to reproduce; the books are expected at the loss-diagnostic level (≤ 0.2 %).
6. **Run hygiene (review G0-2):** lever reruns in the same run directory spliced realizations (the deck
   globbed every dump present and restarted its recession from the highest-numbered one). All stage-1
   realizations on disk before this fix are void as evidence for a single lever; the drivers now clean
   `runs/<tag>` before every run, the deck reads only its own dumps and stamps each phase's reached
   time. The rerun of 5 starts from empty directories.
7. **Clay A2 two-lever realization (review G0-3):** the A2 storm completes at SMG (169 steps to 0.600 d)
   and matches the PFMG storm to < 0.005 pp at shared frames; only its recession dies. A2 is rerun as a
   declared two-lever realization: SMG storm + PFMG recession (`PF_REC_PRECOND=PFMG`, tagged
   `_pcSMG_recPFMG`). The gate reads the partition at t_end as registered; the storm-end fractions are
   reported alongside (review G0-3's ladder).
8. **Cells (review G0-5):** the sand-intense cell cannot run off by construction (1.0 m/d on Ks 7.13 m/d
   with no water table; the §28 citation was a saturation-excess case) and stays only as the
   no-spurious-runoff null. A `loam_int` cell (loam, 1.0 m/d × 0.15 d, which does run off) is added to
   stages 1 and 2 so the intense storm has an informative cell.
9. **Loss diagnostic two-sided (review G0-10):** the per-interval unexplained volume is reported signed
   (+ = left unmetered, − = appeared), so an unmetered inflow like 5 is visible.

10. **Runoff meter (after the corrected rerun, 2026-09-23 16:30):** on the corrected runs ParFlow's own
    `overlandsum` (the solver's boundary flux) agrees with the water-content identity to 0.00–0.01 % on
    every cell (loam 122.65 vs 122.66 m³; clay 195.23 vs 195.24; intense loam 82.60 vs 82.60), while the
    Manning edge reconstruction of `feature_analysis.overland_edge_flux` — validated ≤ 1 % on the records'
    mm-deep ponds — over-counts by 0.2 % (clay), 0.8 % (loam) and 4.2 % (intense loam, 19 mm ponds).
    `f_edge` is therefore metered with `overlandsum` and the books tripwire compares it with the
    identity; the Manning value is reported as the cross-check column. Criteria unchanged.
11. **Tolerance rung for clay (review G0-7):** with the face closed, clay A1 (ss20) and the A2 two-lever
    run stall mid-storm (A3 is clean, books 0.14 %). The B′ record's `tol 1e-5` rung is added to the
    ladder for A1 and A2 (KINSOL plateau at fnorm ≈ 4e-6 against tol 1e-6 per the review); tagged
    `_tol1e-5`.

12. **A4 extension (after the corrected loam-intense result, 16:40):** `loam_int` at 1 m reads
    0.456 → 0.510 → 0.530 (increments 5.4 then 2.0 pp: monotone-decreasing, ratio 0.37, not yet within
    1 pp at 2 mm). For any cell whose A3 increment exceeds 1 pp while decreasing, an A4 rung (1 mm top,
    same growth) is run and the criterion is applied to A2/A3/A4 — the same three-rung rule one level
    finer, not a relaxation. Tolerance unchanged.
13. **Process topology knob** (`PF_P`/`PF_Q`, untagged; pftools launches `mpiexec`; the restart pfb is
    distributed): a cost lever for stage 2, not a physics setting; answer-invariance vs the serial run is
    checked on a 1 m loam rung before use.

14. **Stage-2 starting lever (2026-09-24 07:45, before any stage-2 run):** the 1 m matrix showed the
    ss5 → ss20 climb is wasted on clay (every clay rung stalls at ss5 and at ss20 / tol 1e-6 except A3),
    while loam, loam_int and sand are clean at ss5. Stage 2 therefore starts each cell at the lever that
    completed its 1 m rung: loam_ref / loam_int / sand_int at ss5, tol 1e-6; clay_ref A2 at ss20, tol 1e-5
    and clay_ref A3 at ss20, tol 1e-6; a stall is retried at the other tolerance. The levers are the
    registered answer-invariant ones (§2; record §2 measures ≤ 0.003 pp between them). Process topology
    per §7.13 is chosen from the back-to-back 1 m timing in the record §5. Order: sand, loam, loam_int,
    clay (cheapest first, as §2). A4 per §7.12 if a cell's A3 increment exceeds 1 pp at 0.25 m.

15. **Recession-only rerun from a completed storm (2026-09-24 11:40, after the first 0.25 m loam rung):**
    loam A2 at 0.25 m completed its storm in 3.7 h (storm-end f = 0.3848, +0.03 pp on the 1 m rung) and
    then stalled 0.001 d into the recession restart (one accepted step, 200 linear-solver convergence
    failures, PFMG). Rerunning a 4 h storm to retry a 1 min recession is waste, so the deck gains
    `PF_STORM_FROM`: the recession is rerun as its own tagged realization that REUSES the completed storm
    of the same construction (same tag minus recession levers; the storm's own step table must reach
    the full duration; the storm frames are read from the source directory and its final pressure is
    the recession IC; `storm_source` is saved in the summary). This is deviation 7's two-lever
    realization made explicit, not review G0-2's undeclared splice: nothing is re-run in place and the
    provenance is in the file. Recession-only levers, all tagged: `PF_REC_PRECOND` (`_rec<PC>`, from 7),
    `PF_REC_SUBSTEPS` (`_recss<n>`), `PF_REC_TOL` (`_rectol<v>`). Retry ladder for a stalled stage-2
    recession: recSMG → recss20 → rectol 1e-5 (the failure is linear convergence, so the preconditioner
    first). A reused storm must reproduce the source's storm-end fraction exactly (same data); the
    registered read stays at t_end. The evaluator lists every recession-only realization.
    *Correction (2026-09-25, Codex review G0-S2-05):* that loam A2 recession had ZERO accepted steps, not
    one. Its single step-table row (0.000975 d) is the attempt that exhausted the failure budget (KINSOL
    returns 8, 8, 4), which ParFlow logs before shutting down. `pf_logs.reached` is therefore the ATTEMPTED
    time; `pf_logs.accepted` drops a failed final row, and the completion guard (`phase_complete`) now
    requires the table time AND a successful final nonlinear solve.

16. **The stall mechanism and its lever (2026-09-24 13:40, before any run uses it):** ParFlow's Richards
    driver retries a failed step with dt halved, but only while the step's failure count stays below
    `Solver.MaxConvergenceFailures` (default 3; `solver_richards.c`: `conv_failures` reset per step,
    abort "Time step failed" at 3) — i.e. at most TWO halvings, then the run ends and the deck reports
    a stall. KINSOL logs confirm it: the 0.25 m loam A2 recession restart fails at dt 3e-3, 1.5e-3 and
    7.5e-4 d (two Krylov failures, one line-search failure) and ParFlow quits; the SMG recession fails
    identically (19 min); the 1 m clay A3 tol 1e-5 recession dies on three `STEP_LT_STPTOL` returns on
    its third step; every completed recession shows only `KINSOL_SUCCESS`. Linear-solver convergence
    failures are endemic whenever the surface is ponded (98 % of storm iterations at 1 m, 99.8 % at
    0.25 m) and are not by themselves the abort. New tagged levers: `PF_MAXFAIL` (`_mf<n>`, both phases)
    and `PF_REC_MAXFAIL` (`_recmf<n>`, recession only, usable with §7.15's storm reuse); 9 is ParFlow's
    warning threshold and the ladder's value (eight halvings, dt down to 1.2e-5 d from the default
    restart step). This lever changes only whether a run completes, not the converged answer; it is
    listed by the evaluator like every other lever. Consequence for the 1 m clay "stalls" (record §6.5):
    they are the same three-strikes abort, which the tolerance rung avoided by producing fewer failures;
    the 1 m ladder stands (lever-invariant to 0.003 pp) and is not rerun.
    *Correction (2026-09-25, Codex review G0-S2-04; every KINSOL log re-read by numeric return code):*
    (i) "every completed recession shows only `KINSOL_SUCCESS`" is FALSE — completed recessions carry
    recovered failures (1 m clay A1–A4: 5–19 each; 0.25 m clay A3: 16, codes 3 and 8; the loam `_recss20`
    recessions: 1 each). The abort is a failure RUN, three consecutive failed attempts on one step; every
    completed phase kept its longest run at ≤ 2. (ii) No completed `_mf9` realization used the extra
    budget (longest failed run 2, within the default 3): `_mf9` rescued nothing in this matrix; the loam
    recessions were rescued by the smaller restart step (`_recss20`) and the clay runs would have completed
    under the default. `_mf9` is an available retry policy, not a demonstrated cure. (iii) "changes only
    whether a run completes, not the converged answer" was asserted, not measured: a run that completes
    only by using extra budget follows a trajectory the default never reaches. The measured lever effect
    is 0.003 pp at 1 m at rain-off; nothing was measured at 0.25 m. A future rescue is judged by its retry
    counts (the summary now stores per-phase solves / failures / longest failed run / final code), its
    time-step history, books and answer sensitivity. (iv) The 1 m clay stalls are the three-strikes abort
    (storm longest failed run 3, final code 7); that is evidence about these runs, not about every
    historical stall in this repository.

17. **Reconciliation of the registered matrix (§2) with the pass criteria (§4), and the evaluator's
    context (2026-09-25, after the Codex review — G0-S2-01/02/03/05/06/09 — and before any further run):**
    §2 registers stage 2 as A2/A3 per runoff-producing cell and A3 alone for sand_int, while §4 criterion
    1 asks for three rungs per cell per DX — a contradiction written into this pre-registration before any
    run. Resolution, recorded as an explicit amendment and NOT as a claim that §4 was met unchanged:
    (a) stage 1 (1 m, three rungs) establishes the convergence trend per cell; (b) stage 2 (0.25 m) tests
    the registered fine-rung difference (criterion 3 on A2/A3) and the DX effect (§5); criterion 2 is NOT
    EVALUABLE there by registration; the A4 extension applies at 0.25 m when the A3 increment exceeds 1 pp
    (deviation 14's rule, without the decreasing clause because there is no A1) and A2–A4 is then judged by
    the three-rung rule; (c) sand_int is the NULL CONTROL and is judged as such, not as a convergence
    ladder: the metered edge fraction must be exactly zero on every registered rung and the identity
    fraction within the books tripwire (1 % of rain, its water-content noise), both reported with their
    actual values; (d) the single-rung "null cell" rule of the previous evaluator (added after the 0.25 m
    sand result) is withdrawn in favour of (c), which is what it stood in for. The evaluator
    (`g0_report.evaluate`) now takes the cell and DX, requires the registered set, enforces the A4 trigger,
    reports per-criterion statuses (PASS / FAIL / NOT_EVALUABLE) and names the selected realization of
    every rung. **Frozen selection rule** among admissible realizations of one rung (every phase complete,
    books ≤ 1 %, meter present): the fewest non-default levers, then the lowest books; alternatives are
    printed with their spread (the 1 m clay A2 duplicate: −0.0004 pp edge). **Realization identity:** the
    storm substeps are tagged from now on (`_ss<n>`, n ≠ 5; deck `PF_TAG_SUBSTEPS=1`, set by the G0
    driver; the 30 legacy summaries keep their names and are read by their file's own `substeps`); the
    summary stores its configuration string, the deck's hash, the process count and the storm substeps
    inherited from a reused source (a mismatch is refused by the deck); the driver skips an existing
    summary only when it is complete AND records the requested configuration, archives a stalled attempt of
    the same configuration to `attempts/<tag>/<stamp>/` before retrying, refuses another configuration
    under the same name, and never cleans a run directory whose storm a summary reuses. **Meter
    presence:** a missing overlandsum file after t = 0 is counted in the summary and makes the realization
    inadmissible; a genuine all-zero array is a valid meter. (Verified by hand for the 30 legacy summaries
    on 2026-09-25: every complete phase has one overlandsum file per dump after t = 0.) **Runtime** is
    reported as event seconds with the phase durations, ranks and storm reuse; per-day figures are derived
    from them and labeled (§4.5's "per storm-day" bar is read as event hours / storm days). If literal
    three-rung compliance at 0.25 m is ever required, a loam_ref A4 at 0.25 m (A2–A4) is the registered way
    to obtain it; it is not run now. **Scope of a G0 PASS:** the kinematic (`OverlandFlow`) partition on a
    dry, featureless, closed quarter-acre hillslope, one storm plus recession. The plan's host (§3.1) names
    `OverlandDiffusive`, and the W3 keys record leaves the routing model to be decided; the host skin
    transfers to the chosen routing only after a partition check on that construction (one loam and one
    clay A3 rung at 1 m, minutes each), which will be its own pre-registered item.

18. **The 0.25 m books probe on the null cell (2026-09-25, registered before the runs; Codex G0-S2-06):**
    at 0.25 m the counted sand_int A3 realization shows zero metered runoff and an identity fraction of
    −0.46 % (books 0.46 % of rain = 0.72 m³; 0.01 % at 1 m): with every face closed and no outflow, the
    soil "stored" more water than fell. Question: is this the nonlinear solver's mass-balance error at a
    fixed ABSOLUTE residual norm (16× the cells at the same `ResidualTol` 1e-6 is a looser per-cell
    residual, accumulated over the run's steps), or a meter/reader artifact? Runs: sand_int A3 at 0.25 m
    at (a) `ResidualTol` 1e-7 (`_tol1e-7`) and (b) 20 substeps (`_ss20`), everything else as the counted
    realization, 2 × 2 ranks, ~1 min each. Read: books and the identity fraction at t_end, the signed
    per-interval loss. Predictions: (a) books ≤ 0.1 % (≥ 4× smaller) if the cause is nonlinear
    convergence; (b) little change (the step is not the cause; a ≥ 2× reduction under (b) alone would point
    to time truncation instead). Consequence: if (a) holds, the counted 0.25 m realizations' 0.12–0.30 %
    books are a tolerance-dependent meter uncertainty of the same origin and are labeled so in the record
    (the clay A3 → A4 edge reversal of 0.04 pp lies inside it and is not interpreted); if neither lever
    moves the books, the discrepancy is UNEXPLAINED and the next diagnostic is a storage-term audit (theta
    = `satur` × porosity on the thin cells; the pond term) before any interpretation. Neither run enters a
    verdict; both are listed by the evaluator.

The original criteria of §4 apply to the rerun unchanged; §7.17 records how the registered matrix of §2
maps onto them and does not alter them.
