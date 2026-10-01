# W4b-1d-tol — the host-tolerance diagnostic from identical chunk-start states

**Date:** 2026-10-01. **Pre-registration:** `docs/plans/2026-10-01-W4b-1d-tol-host-tolerance-prereg.md` (`01e4331`,
committed before any build; §7 deviations 1–8). **Build:** `ba5125a` (tests first; suites green before any ParFlow run).
**Parent:** W4b-1d-diag (record `W4b-1d-diag_iterate_archive_replay__2026-09-30.md` §10) and its Codex review, practical
step 2, approved by Arik ("proceed with codex's order"). **Runs:** `~/parflow-runs/w4b1dt/` — 24 one-chunk replays
`r<row>_f<factor>_<dt|dtp>` (22 completed, 2 infeasible) from X0's checkpoints in `~/parflow-runs/w4b1dd/V2_L1/`
(read, never written); the first Y0 and the first, process-killing r21_f0.001 directories kept as `__superseded_*`
(8); the readings in `W4b1dt_gates.json`, the summaries in `W4b1dt.json`, the logs `Y0.log`, `Y0_rerun.log`, `Y1.log`,
`Y2.log`, `Y1_missing.log`, `Y2_missing.log`. Every number below is read from those files. Run set 286 MB.

## 0. What this package established (the headline; the gates and readings in §1–§5)

The construction holds: a one-chunk forced replay from X0's chunk-start checkpoint reproduces the retained attempt of
rows 17, 21 and 254 EXACTLY — the iterate counts and flags, every iterate's residual (difference 0.0), the row's end
inventories and fluxes (0.0), and every host run's native KINSOL step table (**B0 PASS**; FAIL as registered on its
names clause, a construction error of the clause, deviation 3, PASS on the one re-run, which reproduced the first Y0
to the bit) — and the tolerance override writes what it claims on every native step of all 24 replays (**B1 PASS**,
read per ladder rung, deviation 8). The registered decision reading is **"no reading"**: the ulp-level perturbation of
the chunk length diverges the dt / dt′ pair at the registered tolerance on row 17 only (iterate 4, spread 1.025 mm;
rows 21 and 254 reproduce to < 1e-9 m through all 8 iterates), fewer than the two rows the rule requires. The readings
beyond that rule, each from the tables below:

1. **Tightening the host's nonlinear tolerance is not feasible at the dry clay's first wetting with the present inner
   solver** (P-1 held). At row 17 a 10× tighter tolerance multiplies the native steps by 3.6 and the Newton iterations
   by 5 (27 step-tolerance stops); at 100× the Newton iteration hits its cap of 200 on steps, 46 stops, 56 failures,
   the retry ladder's rung 1; at 1000× 592 steps, 13,427 Newton iterations, 131 stops, 166 failures, rungs up to 3, a
   wall of 199 s against 8 s. Row 21 at 100× needs rung 3; at 1000× ParFlow ABORTS on every rung (infeasible). The
   rain-off chunk (row 254) tightens for free: 24 native steps at every factor, Newton maximum 5 → 18, no stops.
2. **The loop under a tighter host tolerance** (P-2 held at row 254, not at row 21): row 254 — flagged at the registered
   tolerance (14.9) — CONVERGES at 10× tighter (0.257 in 8 iterates) and its history is then stable under further
   tightening (0.274, 0.275): the registered tolerance's solve is what the loop could not contract against there. Row
   21 keeps chattering at 10× (51.3) and 100× (82.2) and is infeasible at 1000×: its non-convergence is NOT resolved by
   the host's tolerance. Row 17 converges at every factor (0.677, 0.913, 0.450, 0.389).
3. **The response map's reproducibility gets WORSE as the solver is stressed, not better** (H2's prediction not held):
   at the registered tolerance the pair diverges only at row 17 (iterate 4, 1.025 mm); at 10–1000× tighter the pairs at
   rows 17 and 21 diverge AT ITERATE 0, from identical inputs — 0.189 / 0.403 / 0.099 mm at row 17 and **42.8 mm** / 0.004
   mm at row 21 — while row 254's easy solves stay reproducible at every factor. The ulp perturbation changes the
   stressed solver's native path (its step-tolerance stops and retries); the tightened solves are path-dependent at
   the 0.1–40 mm level.
4. **The chunk's books under the tightening** move by ≤ 1 mL at row 17 (exchange 1.9238 → 1.9235 L, runoff 5.1169 →
   5.1159), ≈ 5 mL at row 21 (exchange 0.5974 → 0.5927 L, end inventory +5 mL) and ≈ 3 mL at row 254 (exchange −0.0463
   → −0.0496 L, runoff 5.0195 → 5.0166) — small, nonzero, and at rows 21 / 254 in one direction.

Not established: a bound on any W4b-1d quantity; the mechanism of row 21's chatter (the tolerance is excluded as its
cause, not replaced); any solver setting for the registered algorithm. Nothing physical changed; no gate, target or
tolerance of W4b-1d changed; R-E's FAIL stands; no validation claim.

## 1. B0 — the one-chunk replay reproduces the retained attempt (FAIL as registered on the names clause → PASS on the one re-run)

X0's checkpoints `c0017`, `c0021`, `c0254`; the archived retained dt (0.003271, 0.000786, 0.00352 d — the attempt after
two halvings at rows 21 / 254); `FEEDBACK_1D` with `on_limit = "flag"`, one forced chunk, a fresh host restored through
`restore_from`. From `W4b1dt_gates.json` `B0` (the re-run; the first Y0 identical on every record):

| row | iterates X0 / replay | flag | max \|Δ scaled residual\| | max \|ΔV_seg\| (m³) | names | restore offset | native step tables compared / differing |
|---|---|---|---|---|---|---|---|
| 17 | 5 / 5 | False / False | 0.0 | 0.0 | repeat | 0 | 5 / 0 |
| 21 | 8 / 8 | True / True | 0.0 | 0.0 | repeat | 16 | 8 / 0 |
| 254 | 8 / 8 | True / True | 0.0 | 0.0 | repeat | 16 | 8 / 0 |

`exchange_wet` and `network_inflow` at the row's end: difference 0.0 on every row. **The first Y0 read FAIL as
registered** on the clause "the host run names repeat X0's" at rows 21 and 254: a checkpoint replay starts the chunk
at attempt 0 and the host's restore counter restarts, so the retained attempt ran as `c0020a0 … c0020r7a0` against X0's
`c0020r16a0 … c0020r23a0` — the names repeat up to the constant offset 16 (the two discarded attempts' host restores).
The evaluator had also paired the native step tables by name and so compared nothing there (deviation 3). The clause
was corrected (the offset reported), the pairing made positional, and Y0 re-run once as §3 prescribes: the re-run's
six replays equal the first's on every record and series (the first kept as `*__superseded_20261001-0932*`). With the
names read up to the offset, every host run's native step table — the step times, Newton counts and return codes —
equals X0's: 5 + 8 + 8 runs, none differing. **B0 PASS.** The replay construction (the archived dt, the pending, the
host restart with its carried step, the sub-model states) is exact, as the registration required before any factor is
read.

## 2. B1 — the override writes the tolerance it claims (PASS, 24 of 24)

Every native step of every replay has `fnormtol used` = f × the rung's registered tolerance (1e-6; 1e-5 on rung 2): 5,
8, 4, 5, 8, 6, 23, 9 steps checked at row 17 (f = 1, 0.1, 0.01, 0.001; dt / dt′), 8, 8, 10, 11, 25, 23, 4, 4 at row 21, 8 at
every row-254 replay — 0 bad. The pfidbs equal X0's on every `Solver.*` key at f = 1 and differ on
`Solver.Nonlinear.ResidualTol` by the factor at f < 1, with a later ladder rung's own keys allowed and reported
(deviation 8: rung 1 and a dump retry change the first native step — e.g. r17_f0.001_dt's third run on rung 1,
`TimeStep.InitialStep` 0.000305 → 7.6e-5; rung 3 the failure budget 3 → 9; rung 2 the tolerance 1e-5 × f). The
`Solver.EvapTrans.FileName` key carries the restore index like the run names (deviation 4; 8 per replay at rows 21 /
254, reported beside the clause). The three extra host runs of r17_f1_dtp (8 iterates against X0's 5) have no X0
counterpart and are unpaired. **B1 PASS.**

## 3. H1 — the native solves and the loop under the tightened tolerance (readings; P-1 held, P-2 held at row 254 only)

Per row and factor, the p = dt replay (`W4b1dt_gates.json` `readings`, `H1`):

| row | factor | iterates | final (scaled) | converged | native steps | Newton total / max per step | step-tol stops | failures | rung max | wall (s) | exchange (L) | capture (L) | runoff (L) | V end (L) |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 17 | 1 | 5 | 0.677 | True | 28 | 487 / 66 | 1 | 1 | 0 | 8.2 | 1.9238 | 11.9325 | 5.1169 | 121.329 |
| 17 | 0.1 | 4 | 0.913 | True | 101 | 2617 / 188 | 27 | 27 | 0 | 24.8 | 1.9236 | 11.9325 | 5.1161 | 121.329 |
| 17 | 0.01 | 6 | 0.450 | True | 207 | 7603 / 200 | 46 | 56 | 1 | 74.7 | 1.9235 | 11.9325 | 5.1159 | 121.329 |
| 17 | 0.001 | 7 | 0.389 | True | 592 | 13427 / 200 | 131 | 166 | 3 | 199.4 | 1.9235 | 11.9325 | 5.1159 | 121.329 |
| 21 | 1 | 8 | 88.216 | False | 32 | 117 / 11 | 0 | 0 | 0 | 6.4 | 0.5974 | 2.9140 | 1.2551 | 151.209 |
| 21 | 0.1 | 8 | 51.297 | False | 128 | 4660 / 161 | 32 | 32 | 1 | 32.8 | 0.5927 | 2.9140 | 1.2545 | 151.214 |
| 21 | 0.01 | 8 | 82.228 | False | 160 | 6069 / 183 | 43 | 43 | 3 | 59.6 | 0.5930 | 2.9140 | 1.2544 | 151.213 |
| 21 | 0.001 | — | — | INFEASIBLE | 23 (4 rungs) | — | 18 | 20 | 3 | 8.9 | — | — | — | — |
| 254 | 1 | 8 | 14.916 | False | 24 | 86 / 5 | 0 | 0 | 0 | 2.5 | −0.0463 | 1.4890 | 5.0195 | 202.870 |
| 254 | 0.1 | 8 | 0.257 | True | 24 | 144 / 7 | 0 | 0 | 0 | 2.7 | −0.0496 | 1.4889 | 5.0166 | 202.872 |
| 254 | 0.01 | 8 | 0.274 | True | 24 | 180 / 10 | 0 | 0 | 0 | 2.8 | −0.0495 | 1.4889 | 5.0166 | 202.872 |
| 254 | 0.001 | 8 | 0.275 | True | 24 | 226 / 18 | 0 | 0 | 0 | 3.1 | −0.0495 | 1.4889 | 5.0166 | 202.872 |

KINSOL return codes over the replay's native steps (1 success, 3 step-length stop, 4 line-search non-convergence, 7
beta-condition failure; every code but 1 and 2 is a convergence failure the host retries at a smaller step): row 17 —
f = 1 {1: 27, 3: 1}; 0.1 {1: 74, 3: 27}; 0.01 {1: 151, 3: 46, 4: 2, 7: 8}; 0.001 {1: 426, 3: 131, 4: 5, 7: 30}. Row 21 — 1
{1: 32}; 0.1 {1: 96, 3: 32}; 0.01 {1: 117, 3: 43}; 0.001 {1: 3, 3: 18, 4: 2} over the four rungs tried
(`c0020a0` … `c0020a3`, fnormtol 1e-9 / 1e-9 / 1e-8 / 1e-9), the last of which ParFlow aborted (its log truncated before
any accepted step; the pftools runner then exits the process — deviation 7; recorded as infeasible on the completion
pass). Row 254 — {1: 24} at every factor.

The iterate histories (scaled by tol_p 2e-4):

```
    r17  f1      dt : 297.19, 150.30, 4.77, 3.47, 0.68 → converged (far:17:3)
    r17  f0.1    dt : 303.77, 153.32, 1.42, 0.91 → converged (far:15:3)
    r17  f0.01   dt : 304.91, 154.15, 1.03, 1.38, 1.83, 0.45 → converged (far:15:0)
    r17  f0.001  dt : 306.28, 154.51, 1.06, 1.91, 1.10, 1.46, 0.39 → converged (far:18:4)
    r21  f1      dt : 401.40, 180.37, 88.85, 15.34, 87.85, 12.73, 11.19, 88.22 → flagged (far:16:2)
    r21  f0.1    dt : 699.35, 155.98, 87.94, 64.35, 162.12, 57.87, 86.04, 51.30 → flagged (far:17:3)
    r21  f0.01   dt : 700.30, 165.75, 75.26, 177.26, 35.30, 90.38, 64.19, 82.23 → flagged (far:17:3)
    r254 f1      dt : 111.92, 17.90, 18.98, 15.08, 11.01, 3.90, 3.31, 14.92 → flagged (far:2:8)
    r254 f0.1    dt : 106.71, 17.84, 14.02, 12.46, 2.10, 2.85, 2.19, 0.26 → converged (fill:0)
    r254 f0.01   dt : 106.73, 17.84, 14.06, 12.55, 2.19, 2.85, 2.30, 0.27 → converged (fill:0)
    r254 f0.001  dt : 106.74, 17.84, 14.06, 12.56, 2.19, 2.86, 2.30, 0.28 → converged (fill:0)
```

- **P-1 (feasibility) held** — at f = 0.001 rows 17 and 21 show the signature (ladder retries up to rung 3; row 21
  infeasible); row 254 does not (rung 0 throughout). The tightened tolerance is met at the first-wetting chunks only
  by Newton iterations running to their cap of 200, dozens of step-length stops per chunk and the retry ladder — and
  not at all at 1000× on row 21. The native cost at row 17 grows 3 / 9 / 24 × in wall. At the rain-off chunk the
  tightening costs +8 % to +24 % of wall.
- **P-2** — at f ≤ 0.01 row 254 converges (held) and row 21 does not (not held). Row 254's convergence appears already
  at 10× and its history then changes by < 0.1 between 10×, 100× and 1000× — the loop's fixed point at that chunk is
  reached once the host's solve is 10× tighter; the first-wetting chunk 21's chatter (50–180 at every feasible factor)
  is not the host's tolerance.
- **The books**: the capture (the delivered pending) is the input and does not move; the exchange, runoff and end
  inventory move by ≤ 1 mL at row 17, by −4.7 / +5 mL at row 21 and by −3.3 / −2.9 / +2 mL at row 254 between f = 1 and
  the tightened factors (the sign the same at every tightened factor). At row 21 a 5 mL move is 0.8 % of the chunk's
  exchange.

## 4. H2 — the response-map spread under an ulp perturbation of the chunk length (readings; the prediction not held)

dt′ = X0's timestamp difference, which differs from the archived dt in its last bits on every row (row 17:
0.003271000000000003 vs 0.003271; 21: 0.000786000000000002 vs 0.0007859999999999999; 254: 0.0035199999999999676 vs
0.0035199999999999997). The pair compared iterate by iterate; the same-input divergence = the first iterate whose host
output far pressures differ by > 1e-9 m with the inputs within 1e-10 m / 1e-12 m³:

| row | factor | pair diverges | divergence iterate | spread (mm) | inputs at that iterate: \|ΔΨ_in\| (m), \|ΔV_mid\| (m³) | iterates compared | dt′ run: iterates / final / converged |
|---|---|---|---|---|---|---|---|
| 17 | 1 | True | 4 | 1.0252 | 1.8e-14, 1.7e-18 | 5 | 8 / 3.143 / False |
| 17 | 0.1 | True | 0 | 0.1886 | 0, 0 | 1 | 5 / 0.628 / True |
| 17 | 0.01 | True | 0 | 0.4033 | 0, 0 | 1 | 4 / 0.655 / True |
| 17 | 0.001 | True | 0 | 0.0993 | 0, 0 | 1 | 4 / 0.826 / True |
| 21 | 1 | False | — | 0 | — | 8 | 8 / 88.216 / False |
| 21 | 0.1 | True | 0 | 42.8036 | 0, 0 | 1 | 8 / 135.256 / False |
| 21 | 0.01 | True | 0 | 0.0037 | 0, 0 | 1 | 8 / 49.998 / False |
| 21 | 0.001 | — | — | — | — | — | infeasible (both) |
| 254 | 1 | False | — | 0 | — | 8 | 8 / 14.916 / False |
| 254 | 0.1 | False | — | 0 | — | 8 | 8 / 0.257 / True |
| 254 | 0.01 | False | — | 0 | — | 8 | 8 / 0.274 / True |
| 254 | 0.001 | False | — | 0 | — | 8 | 8 / 0.275 / True |

- **At the registered tolerance** the pair diverges at row 17 only: iterate 4, inputs within 1.8e-14 m, outputs 1.025 mm
  apart — and the dt′ run then does NOT converge within 8 iterates (3.14 at the limit, flagged) where X0 converged at
  iterate 4 (0.677): the registered run's convergence at row 17 is one path of a path-dependent response. Rows 21 and
  254 reproduce to < 1e-9 m through all 8 iterates: their non-convergence at the registered tolerance is not the
  response map's irreproducibility under this perturbation (deviation 6).
- **The consistency check against X4** (A_tight's row 17): the raw residuals of iterates 0–3 agree to 1.1e-12 relative,
  the divergence iterate is 4 on both, the spread is not — 1.025 mm here against X4's 0.0868 mm. A_tight ran with tol_p
  2e-5, which enters Aitken's floating-point arithmetic at the ulp level (deviation 5), so X4 is a third ulp-level path:
  three inputs within 3e-14 m, three host outputs 0.087–1.0 mm apart.
- **Under the tightened tolerance the pairs at rows 17 and 21 diverge from IDENTICAL inputs at iterate 0** — the ulp
  change of the chunk length changes the stressed native solve's path (its step-length stops and retries differ: at
  row 17, f = 0.01, 46 stops on the dt run against 31 on dt′, rung 1 against rung 2) — by 0.1–0.4 mm at row 17 and by
  42.8 mm (f = 0.1) and 0.004 mm (f = 0.01) at row 21; row 254's unstressed solves (24 steps, no stops) are reproducible
  at every factor. **H2's prediction (the spread at f = 0.01 and 0.001 ≤ 1/10 of f = 1's) is not held** at the one row
  it can be read on (row 17: 0.403 mm at 0.01 against the 0.1025 mm allowed; 0.099 at 0.001).

## 5. The decision reading (registered; read after H1 and H2)

Rows with a divergent pair at f = 1: one (row 17) — fewer than the two the rule requires, so the registered reading is
**"no reading"**: the ulp perturbation did not discriminate on two rows. The "infeasible" branch (precedence, deviation
2) does not apply: it requires P-1's signature at f ≤ 0.01 on every row, and row 254 shows none. Reported beside the
rule, from §3–§4: the host-tolerance hypothesis — the loop fails at the flagged chunks because the host's solve is
inexact and a tighter tolerance removes the irreproducibility — is **supported at the rain-off chunk (row 254:
converges at 10×, for free), refuted at the first-wetting chunk 21 (chattering at 10× and 100×, infeasible at 1000×)
and, as a remedy, contradicted at chunk 17 (the tightened solves are LESS reproducible, path-dependent from iterate 0,
at 3–24 × the cost)**. A design limitation to carry: the spread is one sample of a path-dependent quantity per (row,
factor); the f = 1 row-17 reference (1.025 mm) is itself one sample beside X4's 0.087 mm.

## 6. What this package establishes, and what it does not

Established (the gates): a one-chunk forced replay from X0's checkpoint reproduces the retained attempt exactly,
including the host's native solve step by step (B0); the tolerance factor writes what it claims on every native step
(B1). The readings (no claim beyond them): (1) the host's nonlinear tolerance cannot be tightened by 100–1000× at the
clay's first wetting with the present inner solver — the Newton iteration stagnates at its cap, step-length stops and
the retry ladder multiply, ParFlow aborts at 1000× on row 21; the rain-off chunk tightens for free; (2) the registered
tolerance's inexact solve is the cause of the rain-off flag (row 254 converges at 10× and its history is then stable),
and is NOT the cause of the first-wetting flag at row 21 (chattering at every feasible factor); (3) at the first-wetting
chunks the host's response is path-dependent under an ulp perturbation — 1 mm at the registered tolerance (row 17,
iterate 4), 0.1–43 mm from identical inputs when the solver is stressed by a tighter tolerance — while the rain-off
chunk's response is reproducible; (4) the per-chunk books move by 1–5 mL under the tightening.

Not established: the mechanism of row 21's chatter (the tolerance is excluded, not replaced); what the first-wetting
solves' stagnation is (the Jacobian, the preconditioner, the line search, the step control — the return codes 3, 4, 7
say WHERE KINSOL stops, not why); any bound on a W4b-1d quantity; any setting for the registered algorithm.

Candidates for a SEPARATE registration (none chosen or applied here): (a) a recession-only tightening of the host's
tolerance (×0.1) on the clay ladder — cheap, converts the rain-off flag, moves that chunk's books by ≈ 3 mL; its effect
on R-E's recession metrics is the registered question, not assumed; (b) for the first-wetting chunks, the inner
solver's configuration rather than its tolerance (the Newton stagnation at fnormtol 1e-6 is already visible in X0's
logs: Newton counts to 138, 5.6 % step-length stops) — a question for a solver-configuration diagnostic (Jacobian /
preconditioner / line search / step control), bounded like this one; (c) Codex's alternative for row 21 — the
relaxation / sub-model accuracy experiment — now the open candidate for the first-wetting chatter; (d) a robustness
item: a ParFlow abort kills a coupled run instead of falling to the next ladder rung (the pftools runner exits the
process; deviation 7). The pathway's step 3, W4b-1e's isolated capture-timing experiment, is not gated on any of
these.

## 7. Reproduction (this Mac; the project venv from `technologies/infiltration-runoff-model`)

```
cd network && ../.venv/bin/python -m pytest tests/test_w4b1dt_diag.py -q                       # the mock tests
cd parflow/cases && ../../.venv/bin/python -m pytest test_pf_logs.py -q                       # kinsol_steps / read_pfidb
# Y0 (≈ 1 min), Y1 and Y2 (≈ 10 min each; the process dies at r21_f0.001 on the registered driver of ba5125a —
# the landing's driver records the abort and continues), then the readings and gates
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dt_diag.py --gates Y0 --out ~/parflow-runs/w4b1dt
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dt_diag.py --gates Y1 --out ~/parflow-runs/w4b1dt
PARFLOW_DIR=~/parflow/install .venv/bin/python parflow/cases/w4b1dt_diag.py --gates Y2 --out ~/parflow-runs/w4b1dt
.venv/bin/python parflow/cases/w4b1dt_diag.py --gates W4b1dt_summary --out ~/parflow-runs/w4b1dt   # W4b1dt_gates.json
.venv/bin/python -c "import json;g=json.load(open('$HOME/parflow-runs/w4b1dt/W4b1dt_gates.json'));print(g['B0']['pass_'],g['B1']['pass_'],g['H1']['P_1'],g['H1']['P_2'],g['H2']['prediction'],g['decision'])"
```

## 8. What was built (commit `ba5125a`, and the landing commit)

`parflow_host.py`: `ParFlowHost(tol_factor=)` scaling every ladder rung's `ResidualTol` (`ladder_settings(…,
tol_factor)`; 1.0 bit-identical), the host row's `tol_used` and `native` (M19). `pf_logs.py`: `kinsol_steps`,
`kinsol_native`, `read_pfidb`. `coupler.py`: the iterate archive's `host.native` / `rung` / `tol_used` (schema 3).
`w4b_ladder.py`: `run_coupled(host_tol_factor=)`, `ITERATES_SCHEMA` 3. `w4b1dt_diag.py`: Y0 / Y1 / Y2 (+ the
`_missing` completion passes, deviation 7), `row_steps`, `pair_spread`, `b0_clauses` (names up to the restore offset,
positional natives — deviation 3), `b1_clauses` (rung-aware — deviations 4, 8), `decision` (precedence — deviation 2),
`replay_reading`, the evaluator. Tests: `test_w4b1dt_diag.py` (5), `test_pf_logs.py` (+2). Suites after the build:
network 174 passed + 3 skipped + 2 xfailed, cases 207; after the landing's fixes the same counts (network 174 passed + 3 skipped + 2 xfailed, cases 207).
