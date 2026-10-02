# W4b-1d-tol pre-registration — the host-tolerance diagnostic from identical chunk-start states

**Date:** 2026-10-01 (registered before any build or run). **Parent:** W4b-1d-diag (prereg
`2026-09-30-W4b-1d-diag-iterate-archive-replay-prereg.md`, record
`validation/sanity/W4b-1d-diag_iterate_archive_replay__2026-09-30.md` §10) and its Codex review
(`validation/sanity/W4b-1d-diag_critical_review__2026-09-30.md`, practical step 2: "run one bounded solver diagnostic …
hold the original accepted duration (using the archived `dt`, not timestamp subtraction), pending input, host restart and
carried step, network and radial state fixed. Establish the baseline, then tighten only the host nonlinear tolerance by
predeclared factors. Keep the interface budget, relaxation and sub-model settings fixed … Archive the native solver
step/iteration histories … Do not infer a pressure error directly from the host's algebraic residual threshold").
**Status:** FINAL when committed; deviations go in §7 before the affected gate is evaluated.

**Approved by Arik 2026-10-01:** "proceed with codex's order" on the reply that put this diagnostic first in the
review's order (step 2), ahead of W4b-1e (step 3).

**Label.** W4b-1d-tol ("the host-tolerance diagnostic"). It changes nothing in the registered algorithm of W4b-1d and
nothing in the host's registered solver settings; no gate of W4b-1d or W4b-1d-diag is re-read (R-E's and C1″'s FAILs
stand, T1 stays FAIL-INCOMPLETE). W4b-1e, W4b-1f, W4b-1g keep their labels and follow.

## 0. What this package is

One bounded solver diagnostic, no physics change, no change to the registered loop, no ladder: from three ORIGINAL
chunk-start checkpoints of the clay run X0 (rows 17, 21, 254 — the first-wetting chunk that converged, and two of the
flagged ones), the retained attempt is replayed as ONE forced chunk with everything held fixed — the archived chunk
length, the pending volume, the host's restart incl. its carried native step, the network and radial states, the
interface budget / relaxation / sub-model settings — first at the registered host tolerance, where the replay must
reproduce X0's retained attempt to the bit (the baseline), then with ONLY the host's nonlinear residual tolerance
tightened by pre-declared factors; and, at every factor, the same chunk under a last-bit perturbation of its length (the
perturbation the W4b-1d-diag review found in X4), so that the host's response-map spread at (nearly) identical inputs is
measured as a function of the tolerance. What comes out: whether the host's response is irreproducible at the 0.1 mm
level because of its tolerance (then a tighter tolerance is a candidate to register, with its measured cost), or not
(then the next solver experiment is about the relaxation or the sub-models' accuracy), or whether the tolerance cannot
be tightened at all with the present inner solver (then the question is the solver's configuration). Nothing here
selects a setting for the registered algorithm.

Facts from the code and the archives this registration rests on, read at registration time (NOT predictions):

- **The host's native solver** (`parflow_host.build_host_run`): ParFlow's bundled KINSOL with
  `Solver.Nonlinear.ResidualTol = cfg.tol = 1e-6` on every rung of the per-chunk retry ladder except rung 2, which sets
  `1e-5` (`LADDER = (dict(), dict(dt_div=4.0), dict(tol=1e-5), dict(maxfail=9))`); `StepTol 1e-16`, `MaxIter 200`,
  `EtaChoice EtaConstant 1e-3`, `Globalization LineSearch`, the analytic Jacobian, GMRES with Krylov dimension 20 and 2
  restarts, PFMG; the native time step grows by 1.3 from the carried step `dt0 = min(ParFlow's last step, dt)`,
  `MaxConvergenceFailures 3`. The stop test (`kinsol.c`, `KINStop`): SUCCESS (return 1) when the scaled MAX norm of the
  residual (`KINScFNorm`) ≤ fnormtol; before that test, return 3 (`KINSOL_STEP_LT_STPTOL`) when the scaled Newton step
  < StepTol; return 2 (`INITIAL_GUESS_OK`) when the initial residual ≤ 0.01 × fnormtol. ParFlow's wrapper
  (`kinsol_nonlin_solver.c`) accepts returns 1 and 2 only — a return-3 step is a convergence failure, retried at a
  smaller native step. The printed `fnorm` on the `KINSol nni=` lines is the L2 norm, not the max norm the test uses.
  The residual's units (`nl_function_eval.c`): the discretized volume balance per cell and step [m³] — the accumulation
  term `(s·ρ − s_old·ρ_old)·φ·vol`, the flux terms `dt·u`. A tolerance of 1e-6 m³ per cell is a VOLUME; its pressure
  equivalent is not a fixed number (in a cell of 3.9e-3 m³ it is of the order of millimetres where the specific
  moisture capacity is ~0.1 /m and far larger in a saturated cell, where the balance is carried by the fluxes) — the
  review's instruction stands: no pressure error is inferred from the threshold; the experiment measures.
- **X0's native solves** (`~/parflow-runs/w4b1dd/V2_L1/*.out.kinsol.log`, 643 host runs): 2,542 native steps, all at
  `fnormtol 1e-6` (every run on rung 0, `a0`; no ladder retry in X0); returns 2,400 success and 142 step-tolerance stops
  (5.6 %, each a convergence failure retried); Newton iterations per step median 3, 90th percentile 19, maximum 138,
  with long stagnating tails (e.g. `c0016a0` step 2: 15 iterations with the L2 norm moving 4.5376e-6 → 4.5369e-6); the
  L2 norm at termination exceeds 1e-6 on 71.8 % of the steps (the max norm, which the test uses, is not printed). The
  three rows' runs: row 17's five host runs 5–8 steps, Newton counts up to 66 per step, one step-tolerance stop; row 21's
  24 runs (three attempts × 8) 4–10 steps, up to 55 per step, 5 step-tolerance stops; row 254's 24 runs 3–7 steps, ≤ 6
  per step, none.
- **The three rows** (X0's archive and checkpoints; the series row = the host chunk + 1): row 17 — checkpoint `c0017`
  (host k 16, ic `c0015r4a0.out.press.00001.pfb`, carried step 3.0497e-4 d, pending 11.934 L, V 111.319 L), retained
  attempt 0, dt **0.003271** d, 5 iterates, 297.2, 150.3, 4.77, 3.47, 0.677 (converged), host runs `c0016a0` …
  `c0016r4a0`; X0's timestamp difference t[17] − t[16] = 0.003271000000000003. Row 21 — `c0021` (k 20,
  `c0019r22a0.out.press.00001.pfb`, carried step 1.4516e-4, pending 2.940 L, V 148.867 L), retained attempt 2 (after two
  halvings), dt **0.0007859999999999999** (7.86e-4), 8 iterates, 401.4, 180.4, 88.8, 15.3, 87.9, 12.7, 11.2, 88.216
  (flagged), runs `c0020r16a0` … `c0020r23a0`; timestamp difference 0.000786000000000002. Row 254 — `c0254` (k 253,
  `c0252r5a0.out.press.00001.pfb`, carried step 7.205e-4, pending 1.994 L, V 205.118 L), retained attempt 2, dt
  **0.0035199999999999997** (3.52e-3), 8 iterates, 111.9, 17.9, 19.0, 15.1, 11.0, 3.90, 3.31, 14.916 (flagged), runs
  `c0253r16a0` … `c0253r23a0`; timestamp difference 0.0035199999999999676. On every row the archived dt added to the
  checkpoint's t reproduces X0's t[row] exactly, and the timestamp difference differs from the archived dt in its last
  bits — the registered perturbation.
- **The X4 observation** (W4b-1d-diag record §6, correction of 2026-10-01): at row 17 under the perturbed dt the inputs
  of iterate 4 agreed with X0's to 3.051e-14 m (far pressures), 8.7e-19 m³ (V_mid) and 6.349e-16 m³/d (accepted
  exchange), the iterates 0–3's host outputs were bit-equal, and iterate 4's host output far pressures differed by
  **0.086791 mm** (X0's residual 0.135401 mm, X4's 0.222192). The Aitken weight is scale-invariant in the residual, so
  the tighter tol_p of X4 does not enter its iterates 0–4.
- **The replay mechanism** (W4b-1d-diag M18): `run(start=ck, src_dir=, schedule=[dt], t_end=t_start + dt)` with
  `on_limit = "flag"` (a forced schedule forbids halving). Each retained attempt was its chunk's LAST attempt (row 17 had
  none; rows 21 and 254 had reached `max_halvings`), so a single forced chunk of the retained dt with `max_iter 8` runs
  the same iterates from the same inputs — the baseline's reproduction of X0 is a test of this, not an assumption. R1
  (W4b-1d-diag) established that a fresh-host replay from a checkpoint is deterministic to the bit.

## 1. Questions

1. **B0 — does the one-chunk replay reproduce the retained attempt?** (the construction; a gate)
2. **B1 — does the override set the tolerance it claims?** (every native step's `fnormtol used`; a gate)
3. **H1 — what does tightening the host's residual tolerance do** to the native solves (Newton counts, step-tolerance
   stops, convergence failures, the ladder rung, the wall) and to the interface loop (the iterate history, the final
   residual, the flag)? (readings with registered predictions)
4. **H2 — does the host's response-map spread at (nearly) identical inputs shrink with the tolerance?** (the
   discriminating reading, with a registered prediction and a registered decision reading)

## 2. Construction

### 2.1 M19 — the host tolerance factor and the native-solve record

`ParFlowHost(..., tol_factor=1.0)`: every ladder rung's `ResidualTol` is multiplied by the factor (rung 0: 1e-6·f; rung
2: 1e-5·f) before it is written to the pfidb; the default 1.0 leaves the written value bit-identical. `run_coupled(…,
host_tol_factor=1.0)` passes it. Every host row carries `native`: the KINSOL log's per-step record (the step's time,
its Newton iterations, the initial and final printed residual norm, the return code, the fnormtol used) and the run's
summary (steps, Newton total and maximum per step, step-tolerance stops, convergence failures = returns other than 1
and 2, the ladder rung used), parsed by `pf_logs.kinsol_steps`; the iterate archive's `host` entry carries `native` and
the rung (archive schema 3, a superset of schema 2; `ITERATES_SCHEMA` updated).

### 2.2 The run set (`parflow/cases/w4b1dt_diag.py --gates Y0,Y1,Y2,W4b1dt_summary`, `~/parflow-runs/w4b1dt/`)

For each row r ∈ {17, 21, 254}, factor f ∈ {1, 0.1, 0.01, 0.001} and perturbation p ∈ {dt, dt′}: one replay
`r<row>_f<f>_<p>` from X0's checkpoint `c<row>` with `schedule = [dt_p]`, `t_end = t_start + dt_p`, `FEEDBACK_1D` with
`on_limit = "flag"` (otherwise unchanged: tol_p 2e-4, max_iter 8, Aitken, ω₀ 0.5), `archive_iterates = True`,
`host_tol_factor = f`, the host restored from the checkpoint through `restore_from` (the chunk-start PFB copied from
X0's directory). dt = the archived retained dt (`schedule_from_records`); dt′ = X0's timestamp difference t[r] − t[r−1]
(differs from dt in the last bits on all three rows; had it not, the next representable double would have been used).
24 one-chunk replays, each in its own fresh directory (`_fresh_dir`'s rule: an existing directory is moved aside, never
overwritten). Gates run in their own processes: **Y0** = f = 1, both p (6 replays) → B0, the f = 1 part of B1, the
f = 1 reading of H2; **Y1** = f ∈ {0.1, 0.01, 0.001}, p = dt (9) → B1, H1; **Y2** = f ∈ {0.1, 0.01, 0.001}, p = dt′ (9) →
H2. A replay whose host stalls on every ladder rung (the coupler raises) is recorded as `infeasible` for that (r, f, p)
with its native records, and the gate continues: infeasibility is a registered outcome (P-1), not a stop.

Cost: X0's host runs took 0.3–0.5 s each at f = 1; a one-chunk replay ≈ 8 host runs + the fresh-host restore ≈ 15–30 s;
at tighter tolerances a native solve may take many more Newton iterations and convergence-failure retries, and the
ladder's rungs (step/4, the scaled tol, maxfail 9) may be used: budget ≈ 15 min wall — an expectation, not a gate.

### 2.3 The readings — definitions fixed here

- **Per replay:** the iterate history (scaled by tol_p 2e-4) and the final residual, converged / flagged, the retained
  iterate's accepted exchange, capture, return and spill over the chunk, the host's runoff over the chunk, the end
  inventories (V, pending), every host run's native summary (steps, Newton total and max per step, step-tolerance stops,
  convergence failures, rung, wall), the fnormtol read back from every kinsol log, the replay's wall.
- **H2 per (row, f):** the pair (p = dt, p = dt′) compared iterate by iterate: the input agreement |ΔΨ_in|max [m],
  |ΔV_mid,in|max [m³], |Δaccepted|max [m³/d]; the output difference |ΔΨ_out|max [mm]. The **same-input divergence** = the
  FIRST iterate at which |ΔΨ_out|max > 1e-9 m while the inputs agree to |ΔΨ_in|max ≤ 1e-10 m and |ΔV_mid,in|max ≤ 1e-12
  m³; the **spread** = |ΔΨ_out|max at that iterate. If the pair never diverges within the attempt (the perturbation lands
  on the same floating path), the spread reads 0 and that (row, f) carries NO H2 reading. Also reported at the divergence
  iterate: the two host runs' native step tables (steps, Newton counts, returns) — whether the two solves took different
  native paths.

## 3. Gates (criteria fixed here; every number reported)

| Gate | Statement | Criterion / registered prediction |
|---|---|---|
| **B0** (the construction) | each row's f = 1, p = dt replay against X0's retained attempt | PASS ⇔ the iterate count and the flag equal; every iterate's scaled residual within 1e-10 relative (floor 1e-12); the row's end `V_seg`, `exchange_wet`, `network_inflow` within 1e-10 relative; the host run names repeat X0's; every host run's native step table (step times, Newton counts, return codes) equals X0's. Prediction: PASS. If FAIL: the differing quantity reported, the construction deviation logged and fixed, Y0 re-run ONCE; a second FAIL **stops** Y1 and Y2 |
| **B1** (the override) | every replay's kinsol logs and pfidbs | PASS ⇔ every native step's `fnormtol used` = f × the rung's registered tol (1e-6; 1e-5 on rung 2) within 1e-12 relative, AND the f = 1 replays' pfidbs equal X0's on every `Solver.*` key, AND the f < 1 replays' pfidbs differ from X0's on `Solver.Nonlinear.ResidualTol` only. Prediction: PASS. A FAIL is a construction failure: fixed, the affected gate re-run ONCE |
| **H1** (readings; no pass / fail) | Y1 against Y0 | (P-1, feasibility) at f = 0.001 at least one of the three rows shows native solves that do not meet the tolerance within the budget — step-tolerance stops or convergence failures rising to a ladder retry (rung ≥ 1) on at least one host run, or an `infeasible` replay; (P-2, the loop, the inexact-inner-solve hypothesis's prediction) at f ≤ 0.01 the flagged rows 21 and 254 converge (final scaled residual ≤ 1 within 8 iterates) — read held / not held per row, with the registered caveat that one sequence's convergence is itself sensitive to the perturbation (X4's row 17), so P-2 is reported beside H2 and is not decisive alone |
| **H2** (the discriminating reading; no pass / fail) | Y0 and Y2 pairs | the f = 1 pair at row 17 is a consistency check: its p = dt′ replay's iterates 0–4 equal A_tight's row 17 iterates 0–4 (W4b-1d-diag X4) to 1e-10 and the pair's same-input divergence is at iterate 4 with spread 0.086791 mm (if not, a deviation to understand before H2 is read); the prediction under the inexact-inner-solve hypothesis: on every row whose pair diverges at f = 1, the spread at f = 0.01 AND at f = 0.001 is ≤ 1/10 of the f = 1 spread (row 17: ≤ 0.0087 mm). Read held / not held per row |
| **The decision reading** (registered here; read after H1 and H2; not a gate) | | **"host-tolerance-sensitive"** ⇔ H2's prediction held on ≥ 2 of the rows whose pair diverges at f = 1 — then a tighter host tolerance is a candidate change for a separate registration on the clay run, with its measured cost from H1. **"Not resolved by the host tolerance"** ⇔ H2's prediction not held on ≥ 2 such rows — then the next solver experiment addresses the relaxation or the sub-models' accuracy. **"Infeasible"** ⇔ at f ≤ 0.01 the tolerance cannot be met (P-1's signature on every row) — then the question is the inner solver's configuration (Jacobian, preconditioner, step control), not the tolerance alone. Fewer than 2 rows with a divergent pair at f = 1: **"no reading"** (reported as such; the perturbation did not discriminate) |

## 4. What is built (TDD; mock tests without ParFlow)

`pf_logs.kinsol_steps(path)` (per-step records and the summary; tested on synthetic logs with a step-tolerance stop and
an `INITIAL_GUESS_OK` block, in `parflow/cases/test_pf_logs.py`); `ParFlowHost(tol_factor=)` and the row's `native`
(the factor's effect on the pfidb tested by building the run object and reading its `ResidualTol` back, no ParFlow
run; the native record on a synthetic log); `run_coupled(host_tol_factor=)`; the iterate archive's `host.native` and
`host.rung` (schema 3); the driver `parflow/cases/w4b1dt_diag.py` (Y0–Y2, the readings of §2.3, the gates B0 / B1, the
H1 / H2 readings, the decision reading → `W4b1dt_gates.json`, the summaries `W4b1dt.json`); its tests
(`network/tests/test_w4b1dt_diag.py`, on the responding mock): (i) a one-chunk forced replay from a chunk-start
checkpoint reproduces that chunk's iterate history and series (the B0 clauses), and a wrong checkpoint fails them; (ii)
the same-input divergence and spread on synthetic iterate pairs (no divergence → no reading; divergence at the
registered thresholds; the inputs-differ case excluded); (iii) the B1 clause on synthetic logs and key dictionaries;
(iv) the decision reading's four outcomes on synthetic H2 / H1 inputs.

## 5. Order, cost, stop rules (correctness stops only; no count or wall-time clause is a stop)

1. This file committed. 2. The build with its tests; **stop** if any test of §4 fails after the build (no ParFlow). 3.
Y0; B0 and B1's f = 1 part read. **Stop** Y1 / Y2 after a second B0 FAIL (the one fix-and-re-run of §3 used). 4. Y1,
Y2; B1, H1, H2 and the decision reading. 5. Record `validation/sanity/W4b-1d-tol_host_tolerance_diagnostic__2026-10-01.md`,
plan §12 row, memory, commit; stop for review. Budget: build ≈ 3 h, runs ≈ 15 min wall. The X0 archives and
checkpoints in `~/parflow-runs/w4b1dd/` are read, never written.

## 6. Out of scope, stated

Any change to the registered algorithm of W4b-1d or to the host's registered solver settings (the factor is a labelled
diagnostic on replays only; the default is bit-identical); the ladder's rules; a re-run of X4 or of any W4b-1d run; a
re-reading of any W4b-1d or W4b-1d-diag gate; the loam pad and V3; W4b-1e's questions; a claim about the physical
construction (W4b-1f / W4b-1g); the selection of a solver setting for the registered algorithm (a separate registration
if the decision reading supports one); any validation claim; any retuning.

## 7. Deviations (logged as they happen, before the affected gate is evaluated)

(none at registration)

1. **2026-10-01, §0's X4 fact (found while building H2's reader, before any run):** "the iterates 0–3's host outputs were
   bit-equal" overstated the W4b-1d-diag reading (whose record §6 correction and prereg §7 deviation 10 carry the same
   wording): read from the archives at full precision, X0's and A_tight's row-17 outputs at iterates 0–3 agree to
   ≤ 5.7e-14 m (far pressures; the inputs to ≤ 3.1e-14 m) — rounding-level agreement, not bit equality — and iterate 4's
   output difference is 8.679e-5 m. H2's thresholds (§2.3: inputs within 1e-10 m / 1e-12 m³, divergence above 1e-9 m)
   are unaffected; the W4b-1d-diag record and prereg receive the same dated correction at this package's landing.
2. **2026-10-01, the decision reading's precedence (fixed while building the evaluator, before any run):** §3 did not
   order the four outcomes where they could overlap. Fixed: "infeasible" is read first (a spread measured at a tolerance
   the host did not meet is not a reading of that tolerance), then "host-tolerance-sensitive" / "not resolved" on the
   rows whose f = 1 pair diverges, else "no reading"; a split (one row held, one not) among exactly two divergent rows
   reads "no reading".
3. **2026-10-01, B0 FAILS as registered on its NAMES clause at rows 21 and 254 (the first Y0; the registered miss
   stands; a construction failure of the clause and of the evaluator's pairing, not of the replay):** every numerical
   clause holds exactly on all three rows — the iterate counts (5 / 8 / 8) and flags equal, every iterate's scaled
   residual with difference 0.0, the row's end `V_seg` / `exchange_wet` / `network_inflow` with difference 0.0, and at
   row 17 (names identical) every host run's native step table equal. The clause "the host run names repeat X0's"
   presumed the retained attempt's names repeat; a checkpoint replay starts the chunk at attempt 0 and the host's
   restore counter restarts, so the retained attempt after two discarded ones runs as `c0020a0 … c0020r7a0` against
   X0's `c0020r16a0 … c0020r23a0` (row 254: `c0253a0 …` against `c0253r16a0 …`) — the names repeat UP TO A CONSTANT
   OFFSET of the restore index (16 = the two discarded attempts' host restores). The evaluator had paired the native
   step tables BY NAME, so at rows 21 / 254 it compared nothing (reported "equal" with nothing compared) and, worse,
   B1's pfidb pairing by name compared the replay's `c0020a0` (dt 7.86e-4) with X0's attempt-0 run of that name (dt
   3.142e-3) and reported their timing keys as differences. Fixed before any reading is taken into the record: the
   names clause reads "repeat up to a constant restore offset, the chunk / rung / dump-retry parts equal position by
   position" (`names_repeat`, the offset reported), the native tables and the pfidbs are paired BY POSITION within the
   retained attempt; a replay's runs beyond X0's count (a dt′ replay iterating further) are reported as unpaired. Per
   §3 B0, Y0 is re-run ONCE after the fix (the first Y0's directories kept under `_fresh_dir`'s `__superseded` names;
   the re-run is expected bit-identical to the first — the replays were not the failing construction).
4. **2026-10-01, B1's pfidb clause for the dt′ replays (found with deviation 3, before B1 is read):** the dt′ replay
   of row 17 ran 8 iterates where X0 ran 5, so three of its host runs have no X0 counterpart; they are reported as
   unpaired and excluded from the Solver-key comparison (the fnormtol clause covers them). The timing keys of the
   paired dt′ runs equal X0's (ParFlow's times are rounded to the base unit 1e-6 d before they are written). Found with
   the positional pairing: the key `Solver.EvapTrans.FileName` differs at rows 21 / 254 because the source file's name
   carries the host's restore index (`src0020r16.pfb` against the replay's `src0020.pfb`) — the same restart of the
   counter as deviation 3, a file name and not a solver setting; it is reported beside the clause and excluded from
   "every Solver.* key" (every other Solver key equal).
5. **2026-10-01, H2's f = 1 consistency check against A_tight (read on the first Y0, before H2's prediction is
   read):** the check presumed that A_tight's row-17 chunk and the f = 1, p = dt′ replay follow the same floating-point
   path through iterate 4. They do not: A_tight ran with tol_p = 2e-5, and although Aitken's weight is scale-invariant
   in exact arithmetic it is not bit-invariant in floating point, so A_tight is a DIFFERENT ulp-level perturbation (its
   iterate-4 inputs differ from X0's by 3.05e-14 m, the replay's by 1.76e-14 m). The replay's pair diverges at iterate 4
   as registered, but with spread **1.025 mm** (A_tight's 0.0868 mm): a THIRD host output for three inputs within 3e-14
   m. The check's "spread 0.086791 mm" criterion fails; the divergence iterate reproduces; the sensitivity reading is
   strengthened, not weakened (the spread is a sample of a path-dependent quantity, one sample per factor — a
   limitation of the registered design to carry into the record). The evaluator's check also compared the two runs'
   SCALED residuals (different tol_p): corrected to the raw residuals [mm]. H2's reference spread for row 17 is this run
   set's own f = 1 spread (1.025 mm), as §3 states ("≤ 1/10 of the f = 1 spread").
6. **2026-10-01, the registered perturbation does not discriminate at rows 21 and 254 (read on the first Y0, logged
   before Y1 / Y2 are run):** their dt / dt′ pairs agree to < 1e-9 m in the host's output far pressures through all 8
   iterates (inputs within 1e-15 m): no same-input divergence, so by §2.3 those rows carry NO H2 reading and by §3 the
   decision reading will be **"no reading"** (fewer than 2 rows with a divergent pair) whatever Y1 / Y2 show. The design
   is NOT changed mid-run (a larger perturbation chosen now to force a divergence would select the outcome); the
   non-divergence is itself reported: at the ulp level the host's response at rows 21 / 254 is reproducible to < 1e-9 m,
   so those chunks' non-convergence is not the response map's irreproducibility under this perturbation — row 17's
   sensitivity (native solves with Newton counts up to 66 and step-tolerance stops) is specific. A follow-up with a
   registered larger perturbation set is a candidate for the record's §7, not for this run set.
7. **2026-10-01, Y1 and Y2 died at row 21, f = 0.001 (found on reading the logs after both gates ended with exit code
   1; logged before the completion pass):** at that factor the host's four ladder rungs all failed at the chunk's first
   native steps (KINSOL returns 3 and 4 — the step-length stop and the line search's non-convergence — at fnormtol
   1e-9 / 1e-8) and on the last rung ParFlow itself ABORTED (its log truncated before any accepted step); the pftools
   runner then calls `sys.exit(1)` on a ParFlow abort, which is not the `RuntimeError` the driver caught (§2.2: "a
   replay whose host stalls on every ladder rung … is recorded as `infeasible`"), so the process died and row 254's
   tightened replays were NEVER RUN — they are missing, not infeasible; nothing about row 254 at f < 1 is read from the
   first Y1 / Y2. Fixed: the driver records a `SystemExit` as `infeasible` ("ParFlow aborted", with the rungs' native
   records) and continues; a completion pass (`Y1_missing`, `Y2_missing`) runs ONLY the replays without a summary entry
   (r21_f0.001 and the three r254 factors, both perturbations), in their own fresh directories, the ten completed
   replays untouched (their directories and summary entries are the readings). The registered algorithm is not
   touched: in the registered runs ParFlow never aborted (a failed solve returns normally and the ladder reads the
   log); that an abort would kill a coupled run rather than fall to the next rung is noted as a robustness item for
   the record's §7, not changed here.
8. **2026-10-01, B1's pfidb clause under the ladder's later rungs (found on the first Y1 / Y2's readings, before B1 is
   read into the record):** "the f < 1 replays' pfidbs differ from X0's on `Solver.Nonlinear.ResidualTol` only"
   presumed rung 0 throughout, but P-1 anticipated ladder retries and they happen (row 17 at f = 0.01: rung 1; at
   0.001: rungs up to 3; row 21 at f = 0.1: rung 1; at 0.01: rung 3): a rung changes its own keys by the REGISTERED
   ladder (rung 1 and a dump retry: the first native step and the minimum step; rung 2: the tolerance 1e-5 × f, so the
   ratio to X0's 1e-6 is 10 × f; rung 3: the failure budget 9). The clause is read per run with the rung's own keys
   allowed and the tolerance ratio taken from the rung (`rung_changes` reported beside it); every native step's
   `fnormtol` clause was already rung-aware and passed on every completed replay (every step at f × the rung's tol).
9. **2026-10-02, H1's native-work totals had an inconsistent scope (Codex W4b-1d-tol review finding 3; found on
   re-reading the archive, no new run):** `replay_reading` summed the native record of the ONE retained host run per
   iterate for a completed replay but every log of the directory for an infeasible one, so the H1 table's steps /
   Newton / stops / failures omitted the discarded ladder rungs and dump retries that the wall already covered. Re-read
   from every log of the 24 final directories (225 logs, 3,276 steps): r17_f0.01_dt 207 → 233 steps, 7,603 → 8,448
   Newton iterations, 46 → 57 step-length stops, 56 → 69 failures; r17_f0.001_dt 592 → 943, 13,427 → 24,448, 131 → 227,
   166 → 305; r21_f0.1_dt 128 → 140, 4,660 → 5,127, 32 → 41, 32 → 41; r21_f0.01_dt 160 → 229, 6,069 → 9,506, 43 → 101,
   43 → 101; row 254 and the f = 1 replays unchanged (every run retained). The evaluator reports both scopes labelled
   (`native_retained`, `native_all`); the cost reading strengthens; no gate value changes. The same finding: the record's
   "infeasible at ×100–1000" conflated the registered P-1 SIGNATURE (held: rung ≥ 1 at f = 0.001 on rows 17 and 21) with
   infeasibility — every row-17 replay and row 21 at ×0.01 COMPLETED (expensive: the ladder's rungs 1–3, wall 8 → 199 s,
   no wall threshold was registered); only row 21 at ×0.001 is infeasible. The record's wording corrected.
10. **2026-10-02, B1 was weaker than its description (finding 4; the archive re-read, no new run):** `kinsol_native`
   stores the DISTINCT fnormtol values per run and `b1_clauses` counted those, so the record's "5, 8, … steps checked"
   were run × distinct-value counts (r17_f1_dt: 5 runs, 28 native steps); an empty pfidb list, or a run with an empty
   fnormtol list beside a valid one, passed; the rung keys were exempted rather than validated (deviation 8); only the
   retained runs' pfidbs were paired. Corrected: the clause takes EVERY native log of the replay directory
   (`steps_all_in_dir`: the retained runs, the failed rungs, the dump retries) and counts real steps, each step's
   fnormtol required; every host run the iterate records name must have a table; every pfidb of the directory is paired
   with X0's run at its restore index (X0's restores of a chunk differ on `Solver.EvapTrans.FileName` only — verified
   on chunks 16 and 20; a run beyond the reference's count pairs with the last, reported) and the ladder keys are
   VALIDATED against the host's own rule (`ladder_expectations` from `ph.ladder_settings` / `build_host_run` / the
   dump retry's × 0.8: the tolerance, the first step rnd(step / div) × 0.8^m within one BASE unit, the minimum step
   from it, rung 3's budget); empty evidence fails unless the mock exception is explicit (`require_evidence=False`).
   Re-read: 225 logs, 3,276 steps, 225 pfidbs, 0 bad — every changed ladder key equals the rule's value (row 17: rung 1
   step 7.6e-5 d, rung 2 tolerance 1e-5 × f, rung 3 budget 9, the dump retry 0.000244 d; row 21: 3.6e-5 and the dump
   retry 2.9e-5 d). **B1 PASS unchanged**, on the amended, rung-aware construction rule (deviation 8), which the record
   now names as such. Tests: the B1 test rewritten (real steps, missing evidence, a failed rung's pfidb and steps, each
   ladder key's value), a test of the two native scopes.
11. **2026-10-02, B0 permitted absent native tables on both sides (finding 4):** `b0_clauses` skipped a position with
   None on both sides, so a replay without KINSOL logs would pass the native clause. A completeness requirement added
   (`native.complete`: every retained run on BOTH sides carries a non-empty table; `require_native=True` by default; the
   mock test, whose host writes no log, passes False explicitly). The archive: complete at every row (28 / 32 / 24 steps
   on both sides at rows 17 / 21 / 254). B0 PASS unchanged.
12. **2026-10-02, the H1 table's "capture" column was the chunk's END PENDING, not the delivered input (finding 5):**
   record §3 said "the capture (the delivered pending) is the input and does not move" while the column read
   `ledger['pending']` (the chunk's own new capture) and the fixed input is `network_inflow` (the delivered pending).
   They differ (row 17: 11.933928 L delivered, 11.932547 L new capture; 21: 2.939507 / 2.914035; 254: 1.994282 /
   1.489031) and at row 254 the new capture DOES move under the tightening (−0.105588 mL at ×0.1, with the return
   +1.146077 mL and the spill +0.105588 mL) — the column showed it (1.4890 → 1.4889) and the sentence denied it. The
   evaluator reports the delivered input, the new capture (= delivered + pending_end − pending0, the W4b-1d-diag
   definition), the end pending, the return and the spill as distinct quantities; the table relabelled.
13. **2026-10-02, "IDENTICAL inputs" at the divergent iterates is not literal (finding 2):** the interface vectors
   (Ψ_in, V_mid_in) agree to the bit, but the chunk length enters the source field's rates, so the source PFB the host
   reads differs at roundoff (7.11e-14 at row 17, 1.99e-13 at row 21, in the field's units; the restart pressure
   identical, 0.0), and in three of the five divergent pairs the retained host run itself differs by a retry path: r17
   ×0.01 `c0016a1` (rung 1) against `c0016a0`; r17 ×0.001 `c0016a3d1` (rung 3 after a dump retry) against `c0016a0`;
   r21 ×0.1 `c0020a1` (first step 3.6e-5 d) against `c0020a1d1` — the dt′ run's rung-1 attempt dumped at 0.0007850036 d
   before the 0.000786 d endpoint, the dump check rejected it (rightly: accepting an early dump would restore the
   W4b-1d deviation-8 accounting defect) and the dump retry with first step 2.9e-5 d was retained; its end pressure
   field differs from the dt run's by 75.677 mm, of which 42.804 mm is in the sampled far pressures. H2 therefore
   measures the sensitivity of the COMPLETE host driver (the nonlinear stop, the adaptive native stepping, the retry
   selection) to a roundoff-scale change of its inputs, not the nonlinear solver's error at identical native inputs;
   all six repeated Y0 runs reproduce their first runs exactly, so there is no nondeterminism at identical native
   inputs. The evaluator adds `native_inputs` per pair (the runs, rungs, first steps, the source / restart /
   end-pressure differences, the native path); the record's wording corrected, and the "WORSE" / "contradicted" /
   "excluded" readings narrowed (finding 1): the spreads at the first divergent iterate (iterate 4 at f = 1, iterate 0
   tightened) are not matched-state error estimates and one pair per factor is not a distribution; what is read is
   that the first-wetting response is sensitive at every factor, that both perturbations converge at every tightened
   factor where one of two did at f = 1 (samples, not a remedy), and that tightening alone did not resolve row 21
   within the registered interface budget — its mechanism unresolved, the host not excluded.
