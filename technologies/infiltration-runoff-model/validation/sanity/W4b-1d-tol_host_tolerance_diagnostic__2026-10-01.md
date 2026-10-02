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

**Correction 2026-10-02 (the Codex review, §9).** The gates and the decision reading stand; four of the headline's
readings overreach the evidence and are narrowed, the originals kept above. (1) "not feasible" conflated the registered
P-1 SIGNATURE (held) with infeasibility: every row-17 replay and row 21 at ×0.01 COMPLETED — expensive (the ladder's
rungs 1–3; wall 8 → 199 s at row 17, no wall threshold was registered), and the native counts above are the RETAINED
runs' only; over every run of the replay directory (the discarded rungs and dump retries the wall already covers)
row 17 at ×0.01 is 233 steps / 8,448 Newton iterations / 57 stops / 69 failures and at ×0.001 943 / 24,448 / 227 / 305
(§3, deviation 9); only row 21 at ×0.001 is infeasible. (2) Row 254: the intervention evidence stands at this chunk
(both perturbations go from flagged to converged at ×0.1, stay converged at ×0.01 / ×0.001 on rung 0 with 24 native
steps and similar histories) — it does not show an exact fixed point, a unique error mechanism or the effect on the
full recession. Row 21: "NOT resolved by the host's tolerance" is read as **"tightening alone did not resolve row 21
within the registered interface budget; its mechanism remains unresolved"** — the tightened solves are themselves
sensitive and take different retry paths, so they supply no accurate reference against which the host's error could
be excluded; P-2's miss there is a registered miss of the prediction, not an exclusion of the host. (3) "gets WORSE"
is withdrawn: the pairs diverge EARLIER under tightening (iterate 0 against iterate 4) with sampled spreads 0.19 /
0.40 / 0.10 mm against 1.03 mm at f = 1 — the two readings are not matched-state error estimates and one pair per
factor is no distribution; both perturbations converge at every tightened factor where one of two did at f = 1
(samples, not a remedy or its refutation). "From identical inputs" is not literal: the interface vectors agree to the
bit, the source field the host reads differs at roundoff (7.1e-14 / 2.0e-13) and in three of the five divergent pairs
the retained host run differs by a retry path (§4, deviation 13) — H2 measures the sensitivity of the complete host
driver, not of the nonlinear solve at identical native inputs. (4) "the capture … does not move" was wrong: the
column was the chunk's END PENDING (the new capture), not the delivered input, and at row 254 it moves (−0.106 mL,
with the return +1.146 mL and the spill +0.106 mL; §3, deviation 12). "Not established: … (the tolerance is excluded
as its cause, not replaced)" is withdrawn: the mechanism of row 21's chatter is unresolved, the host not excluded.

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

**Correction 2026-10-02 (§9 finding 4, deviation 11).** The native clause skipped a position without a step table on
either side, so a replay without KINSOL logs would have passed it; a completeness requirement was added (every
retained run on BOTH sides carries a non-empty table). The archive is complete: 28 / 32 / 24 native steps on both
sides at rows 17 / 21 / 254, compared step by step, none differing. B0 PASS unchanged (`W4b1dt_gates.json`
regenerated 2026-10-02; the landing's file kept as `W4b1dt_gates__landing_2026-10-01.json`, no gate value changed).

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

**Correction 2026-10-02 (§9 finding 4, deviation 10).** "5, 8, 4, 5, … steps checked" were NOT native-step counts:
the clause counted each run's DISTINCT `fnormtol` values (one per run), so they are run counts. It also accepted
missing evidence (an empty pfidb list, a run with an empty tolerance list beside a valid one), exempted the rung keys
instead of validating them, and paired the retained runs' pfidbs only. Re-read with the corrected clause over EVERY
native log and pfidb of the 24 final directories: **225 logs, 3,276 native steps, 225 pfidbs, 0 bad** — row 17 (f = 1,
0.1, 0.01, 0.001; dt / dt′) 28 / 52, 101 / 122, 233 / 159, 943 / 569 steps in 5 / 8, 4 / 5, 8 / 6, 23 / 9 runs; row 21
32 / 32, 140 / 167, 229 / 231, 23 / 23 steps in 8 / 8, 10 / 11, 25 / 23, 4 / 4 runs; row 254 24 steps in 8 runs at every
replay. Every step's `fnormtol used` = f × its rung's tolerance; every pfidb — the failed rungs and dump retries
included — equals X0's run at its restore index on every key but the source file's name and the ladder keys, whose
values equal the host's own rule (rung 1's first step 7.6e-5 d at row 17 and 3.6e-5 d at row 21, the dump retries
0.000244 and 2.9e-5 d, rung 2's 1e-5 × f, rung 3's budget 9); the dt′ replays' runs beyond X0's count (r17_f1_dtp 3,
r17_f0.01_dt 1, r17_f0.001_dt 6) are paired with X0's last run of the chunk and reported. **B1 PASS on the amended,
rung-aware construction rule** (deviation 8), not on the literal registered "ResidualTol only" rule, which conflicted
with the retries P-1 anticipated.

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

**Corrections 2026-10-02 (§9 findings 3 and 5, deviations 9 and 12).** (a) The table's native columns are the RETAINED
host runs' (one per iterate); the wall covers every run of the replay, the discarded ladder rungs and dump retries
included. Over every native log of the replay directory (`native_all`; p = dt):

| row | factor | runs (logs) | native steps: retained → all | Newton total: retained → all | Newton max | step-tol stops: retained → all | failures: retained → all | rung max |
|---|---|---|---|---|---|---|---|---|
| 17 | 1 | 5 | 28 → 28 | 487 → 487 | 66 | 1 → 1 | 1 → 1 | 0 |
| 17 | 0.1 | 4 | 101 → 101 | 2617 → 2617 | 188 | 27 → 27 | 27 → 27 | 0 |
| 17 | 0.01 | 8 | 207 → **233** | 7603 → **8448** | 200 | 46 → **57** | 56 → **69** | 1 |
| 17 | 0.001 | 23 | 592 → **943** | 13427 → **24448** | 200 | 131 → **227** | 166 → **305** | 3 |
| 21 | 1 | 8 | 32 → 32 | 117 → 117 | 11 | 0 → 0 | 0 → 0 | 0 |
| 21 | 0.1 | 10 | 128 → **140** | 4660 → **5127** | 171 | 32 → **41** | 32 → **41** | 1 |
| 21 | 0.01 | 25 | 160 → **229** | 6069 → **9506** | 183 | 43 → **101** | 43 → **101** | 3 |
| 21 | 0.001 | 4 | — → 23 | — → 1300 | 200 | — → 18 | — → 20 | 3 (infeasible) |
| 254 | 1 / 0.1 / 0.01 / 0.001 | 8 | 24 → 24 | 86 / 144 / 180 / 226 (unchanged) | 5 / 7 / 10 / 18 | 0 | 0 | 0 |

The cost reading strengthens; "cannot be tightened by 100–1000×" is withdrawn for "expensive": every row-17 replay
completes (wall 8 → 199 s; no wall threshold was registered), row 21 completes at ×0.01, and only row 21 at ×0.001 is
infeasible. At the rain-off chunk the increment is small, not zero (Newton 86 → 144 / 180 / 226).
(b) The "capture (L)" column above is the chunk's END PENDING — the chunk's own new capture — not the delivered input,
which is `network_inflow` (the pending delivered at the chunk start) and is fixed by construction. The books as
distinct quantities (p = dt; litres; the differences from f = 1 in mL):

| row | factor | delivered (fixed) | new capture | return | spill | exchange | runoff | V end |
|---|---|---|---|---|---|---|---|---|
| 17 | 1 | 11.933928 | 11.932547 | 0 | 0 | 1.923847 | 5.116852 | 121.329003 |
| 17 | 0.1 / 0.01 / 0.001 | = | = | 0 | 0 | −0.292 / −0.303 / −0.320 mL | −0.724 / −0.925 / −0.924 mL | +0.292 / +0.303 / +0.320 mL |
| 21 | 1 | 2.939507 | 2.914035 | 0 | 0 | 0.597444 | 1.255074 | 151.208907 |
| 21 | 0.1 / 0.01 | = | = | 0 | 0 | −4.700 / −4.404 mL | −0.578 / −0.717 mL | +4.700 / +4.404 mL |
| 254 | 1 | 1.994282 | 1.489031 | 4.288259 | 0.313854 | −0.046311 | 5.019493 | 202.869842 |
| 254 | 0.1 / 0.01 / 0.001 | = | −0.106 / −0.105 / −0.105 mL | +1.146 / +1.139 / +1.140 mL | +0.106 / +0.105 / +0.105 mL | −3.256 / −3.233 / −3.235 mL | −2.856 / −2.862 / −2.862 mL | +2.109 / +2.094 / +2.095 mL |

At the first-wetting chunks the delivered input and the new capture do not move (no return, no spill: the network is
filling); at the rain-off chunk the new capture, the return and the spill all move by 0.1–1.1 mL with the exchange and
the runoff. These are small local changes; they bound nothing over a storm or a recession.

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

**Correction 2026-10-02 (§9 finding 2, deviation 13).** "From IDENTICAL inputs" is not literal. What the two host runs of
each pair were given and did at the divergence iterate (`W4b1dt_gates.json` `H2.<row>.native_inputs`; the field
differences in the fields' own units, the restart pressure identical on every pair):

| row | factor | iterate | retained runs dt / dt′ (first step, d) | native path (step times, returns) | steps | max \|Δ source field\| | max \|Δ end pressure\| (mm) | far spread (mm) |
|---|---|---|---|---|---|---|---|---|
| 17 | 1 | 4 | `c0016r4a0` / same (0.000305) | differs | 5 / 8 | 7.1e-14 | 11.645 | 1.0252 |
| 17 | 0.1 | 0 | `c0016a0` / same (0.000305) | differs | 33 / 30 | 7.1e-14 | 7.747 | 0.1886 |
| 17 | 0.01 | 0 | `c0016a1` (7.6e-5, rung 1) / `c0016a0` (0.000305) | differs | 38 / 37 | 7.1e-14 | 14.203 | 0.4033 |
| 17 | 0.001 | 0 | `c0016a3d1` (0.000244, rung 3, dump retry) / `c0016a0` (0.000305) | differs | 138 / 98 | 7.1e-14 | 3.951 | 0.0993 |
| 21 | 1 | (none) | `c0020a0` / same (0.000145) | equal | 4 / 4 | 2.0e-13 | 1.3e-12 | 0 |
| 21 | 0.1 | 0 | `c0020a1` (3.6e-5) / `c0020a1d1` (2.9e-5, dump retry) | differs | 19 / 17 | 2.0e-13 | **75.677** | 42.8036 |
| 21 | 0.01 | 0 | `c0020a1` / same (3.6e-5) | equal | 31 / 31 | 2.0e-13 | 0.032 | 0.0037 |
| 254 | every | (none) | `c0253a0` / same | equal | 3 / 3 | 5.9e-12 | ≤ 2.5e-12 | 0 |

The chunk length enters the source field's rates, so the source PFB differs at roundoff; the interface vectors are
bit-equal. In three of the five divergent pairs the retained host run differs by a RETRY PATH: at row 21 ×0.1 the dt′
run's rung-1 attempt dumped at 0.0007850036 d, before the 0.000786 d endpoint — the dump check rejected it (rightly:
an early dump is the W4b-1d deviation-8 accounting defect) and the dump retry with first step 2.9e-5 d was retained;
its end pressure field differs from the dt run's by 75.677 mm, of which 42.804 mm is in the sampled far pressures. So
H2 measures the sensitivity of the complete host driver — the nonlinear stop, the adaptive native stepping, the retry
selection — to a roundoff-scale change of its inputs; it does not isolate the nonlinear solver's error from the
time-discretisation and retry effects. Where the native path is the SAME (row 21 ×0.01: 31 steps with equal times and
returns) the 2e-13 source difference still moves the end pressure by 0.032 mm, while at row 21 f = 1 and at row 254 the
same-size difference moves it by ≤ 2.5e-12 mm: the amplification is the stressed solve's, not the perturbation's.
All six repeated Y0 runs reproduce their first runs exactly, so there is no nondeterminism at identical native inputs.
A causal solver diagnostic would freeze the complete forcing and restart fields and match the native time schedule,
with the time refinement measured separately.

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

**Correction 2026-10-02 (§9 finding 1).** "Refuted at the first-wetting chunk 21" and "as a remedy, contradicted at
chunk 17" overreach. Row 21: tightening alone did not resolve the chunk within the registered interface budget (8
iterates, the registered relaxation and ladder); a more accurate host response could still contribute without being
sufficient, and the tightened solves supply no accurate reference — the mechanism is unresolved. Row 17: both
perturbations converge at every tightened factor where one of two did at f = 1, the sampled spreads are smaller
(0.19 / 0.40 / 0.10 mm against 1.03) though the divergence comes at iterate 0 instead of 4, and the cost is 3–24 ×:
unresolved sensitivity at substantial cost, neither a remedy nor its refutation. Row 254's "supported" is local
intervention evidence at this chunk, which is what the separately registered recession candidate (§6 (a)) would test
over a recession. The registered H2 prediction fails on its ×0.01 clause (0.403 > 0.1025 mm) while its ×0.001 clause is
met (0.099 ≤ 0.1025) — a registered miss, read as registered.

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

**Corrections 2026-10-02 (§9).** Reading (1): "cannot be tightened by 100–1000×" → the registered P-1 signature held
(rungs ≥ 1 at ×0.001 on rows 17 and 21); tightening is EXPENSIVE at the dry clay's first wetting (every row-17 replay
completes at 3–24 × the wall, with the Newton cap, the step-length stops and the ladder's rungs 1–3 — 943 native steps
and 24,448 Newton iterations over 23 runs at ×0.001) and INFEASIBLE at row 21 ×0.001 only; the rain-off chunk tightens
at a small cost (Newton 86 → 226). Reading (2): the inexact solve is the rain-off flag's cause at THIS chunk as
intervention evidence (flagged → converged at ×0.1 under both perturbations, stable to ×0.001), not a demonstrated
fixed point nor a recession result; at row 21 tightening alone did not resolve the chunk within the registered
budget — the host is not excluded. Reading (3): the first-wetting response is sensitive at every factor to a
roundoff-scale change of the host's inputs (the source field; and in three pairs a different retry path), 1 mm at
f = 1 and 0.1–43 mm tightened — the sensitivity of the complete host driver, not of the nonlinear solve at identical
native inputs; the rain-off response is reproducible. Reading (4): the books move 0.3–4.7 mL (exchange), 0.6–2.9 mL
(runoff) and, at the rain-off chunk only, 0.1–1.1 mL in the new capture, return and spill. "Not established": the
mechanism of row 21's chatter is unresolved (the host NOT excluded); the first-wetting solves' stagnation is
unexplained; no bound; no setting. Candidate (b) is reordered: before any Jacobian / preconditioner / line-search
change, the controlled host-only comparison of §4's correction (frozen forcing and restart fields, a matched native
schedule, the time refinement measured separately) — these data do not say which solver component to change.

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

`W4b1dt_gates.json` was regenerated 2026-10-02 with the corrected evaluator (the landing's file kept beside it as
`W4b1dt_gates__landing_2026-10-01.json`; the log `summary_review_2026-10-02.log`): B0 / B1 PASS, P-1 / P-2, the H2
spreads and the decision reading identical; the new fields `B1.totals`, per replay `steps_checked` (real steps),
`beyond_reference`, `rung_changes` with expected values, `native_retained` / `native_all`, the books as distinct
quantities, `H2.<row>.native_inputs`.

## 8. What was built (commit `ba5125a`, and the landing commit)

`parflow_host.py`: `ParFlowHost(tol_factor=)` scaling every ladder rung's `ResidualTol` (`ladder_settings(…,
tol_factor)`; 1.0 bit-identical), the host row's `tol_used` and `native` (M19). `pf_logs.py`: `kinsol_steps`,
`kinsol_native`, `read_pfidb`. `coupler.py`: the iterate archive's `host.native` / `rung` / `tol_used` (schema 3).
`w4b_ladder.py`: `run_coupled(host_tol_factor=)`, `ITERATES_SCHEMA` 3. `w4b1dt_diag.py`: Y0 / Y1 / Y2 (+ the
`_missing` completion passes, deviation 7), `row_steps`, `pair_spread`, `b0_clauses` (names up to the restore offset,
positional natives — deviation 3), `b1_clauses` (rung-aware — deviations 4, 8), `decision` (precedence — deviation 2),
`replay_reading`, the evaluator. Tests: `test_w4b1dt_diag.py` (5; 7 after the review's corrections, §9), `test_pf_logs.py` (+2). Suites after the build:
network 174 passed + 3 skipped + 2 xfailed, cases 207; after the landing's fixes the same counts (network 174 passed + 3 skipped + 2 xfailed, cases 207).

## 9. The Codex review (2026-10-01) integrated 2026-10-02

Review: `validation/sanity/W4b-1d-tol_critical_review__2026-10-01.md` (untracked). Its disposition — accept the
diagnostic evidence with corrections to the interpretation and the evaluator — is adopted. Every number it cites was
reproduced from the archive before any text changed; the originals above are kept, the dated corrections follow them;
prereg §7 deviations 9–13.

| # | finding | reproduced | action |
|---|---|---|---|
| 1 | "excluded as row 21's cause", "as a remedy contradicted", "gets WORSE" turn a failed intervention into a causal exclusion; row 17 converges in both perturbations at every tightened factor; the H2 metric is not a matched-state estimate | the H2 table: both row-17 runs converge at f < 1; the ×0.001 clause met (0.099 ≤ 0.1025), the ×0.01 clause not | wording narrowed at §0, §3, §5, §6: row 21 "not resolved within the registered budget, mechanism unresolved"; row 17 "unresolved sensitivity at substantial cost"; row 254 kept as local intervention evidence with its limits |
| 2 | "IDENTICAL inputs" is not literal: the source field differs at roundoff; the row-21 ×0.1 spread includes a dump-retry path change (dump at 0.0007850036 d; `c0020a1d1` first step 2.9e-5; the fields 75.677 mm apart) | source 7.11e-14 / 1.99e-13, restart 0.0, end pressure 75.677 mm, the dump time and the retry's step — all from the archive; and the retained runs differ at r17 ×0.01 / ×0.001 too | §4 correction with the native-inputs table; `pair_native_inputs` in the evaluator (deviation 13) |
| 3 | H1's native totals omit the failed rungs and dump retries (207 → 233, 592 → 943, 128 → 140, 160 → 229 steps …); "cannot be tightened" overstates — every row-17 replay completes | every figure, from the 225 logs | both scopes reported and labelled (`native_retained`, `native_all`); "infeasible" → "expensive" except row 21 ×0.001 (deviation 9) |
| 4 | B1 counted distinct tolerance values, accepted missing evidence, exempted the rung keys, paired the retained pfidbs only; B0 permitted absent tables | `kinsol_native.fnormtol` is a set; `b1_clauses` passed on empty lists; r17_f1_dt 5 runs / 28 steps | the clause rewritten (real steps over every log, the evidence required, the ladder keys validated against the host's rule, every pfidb paired by restore index), B0's completeness clause; 3,276 steps / 225 pfidbs re-read, both gates PASS unchanged (deviations 10, 11) |
| 5 | the H1 "capture" column is the end pending, not the delivered input; at row 254 ×0.1 the new capture −0.1056 mL, the return +1.146 mL, the spill +0.1056 mL | the gates JSON's `delivered_m3` / `pending` | the books as distinct quantities in the evaluator and the §3 table (deviation 12) |

**Pushback kept (stated to Arik):** none on the facts. On wording, two retained with their limits: (i) at row 254 the
tightening is read as the cause of THIS chunk's flag — intervention evidence (flagged → converged at ×0.1 under both
perturbations, stable to ×0.001, rung 0, 24 steps), which the review itself calls "much stronger local intervention
evidence" — with the review's limits adopted (no exact fixed point shown, no unique mechanism, no recession result);
(ii) the review's "improved convergence in these sampled pairs" at row 17 is not adopted either — one pair per factor
and two unmatched divergence iterates establish neither an improvement nor a worsening; the record says what was
sampled.

**The call:** B0 and B1 PASS (B1 on the amended rung-aware rule); the decision reading "no reading" as registered;
P-1 held as the registered signature, P-2 held at row 254 and not at row 21; H2's prediction a registered miss. No
gate, target, tolerance or physical setting changed; R-E, C1″ and T1 keep their prior failures; no validation claim.
Next, in the review's order and Arik's: W4b-1e's isolated capture-timing registration (prescribed common
host-pressure and capture histories, equal total admission, explicit pending accounting, only the handoff timing
varied; the earlier safeguard against an implicit end-capacity rule kept); the recession ×0.1 candidate stays a
separately registered numerical candidate to be tested over a matched recession before any generalisation; any
first-wetting solver work starts with the controlled host-only comparison, not a configuration ladder.

**Verification (2026-10-02):** the gates JSON regenerated with the corrected evaluator — every gate value identical to
the landing's (kept beside it); the review's audit figures (155 interface evaluations, 3,276 steps in 225 logs, the six
Y0 repeats exact, source discrepancy ≤ 2.69e-17 m³) are the review's own; this integration re-read the 225 logs /
3,276 steps / 225 pfidbs and the raw PFB fields of the seven divergent-or-baseline pairs. Tests: `test_w4b1dt_diag.py`
5 → 7 (the B1 test rewritten; the two native scopes; the pair's native inputs on synthetic PFBs). No ParFlow run.
