# Registration: a sloped subsurface, chain of in-house units against an in-house strip (2026-12-21)

- Written by the reviewer (pids-5d). Approved by Arik, 2026-12-21 ("I confirm, please proceed", his answer to the
  reviewer's question: "Do you confirm the two relayed decisions, and may I register the sloped test with slopes of 2 %
  and 10 % and a closed downslope end?"). The two decisions he confirmed: loam's working mesh is F2 and clay's stays F1; the
  next package is a sloped subsurface, chain against strip.
- It follows the chain test (registration 48e5bd2, record a917594) and the loam mesh study (registration 0aebcd9, record
  4d15e43). Terms, constructions (STRIP-9, CHAIN-9, the transfer rule), observables, marks, reading times and gates H0, H2
  and H5 are those of 48e5bd2 unless this page says otherwise.
- **Amended once, after the verification's values were seen: §11** (two verification tolerances; Arik's approval of
  2026-12-21). The text of §4 and §9 below is left as first registered.
- Gates are fixed here before any code. The builder (pids-03) builds nothing before this page is committed, and runs
  nothing before the build addendum (§9) is accepted by the reviewer.

## 1. Question

Every run so far has a level soil under a sheet that flows on a 2 % slope. With the soil tilted, soil water moves downslope
through the planes between the units of a strip. A chain's units are closed at their sides and pass on surface water only.

Question: with the soil and the sheet on the same slope, does the chain of nine closed units still reproduce the strip
within the registered marks, at slopes of 2 % and 10 %, in loam (F2) and clay (F1)?

Stated before any run:

- The builder's hand estimate (not a run): the saturated downslope flux through a plane over the 0.9 d event is about
  1.6 L/m in loam and 0.9 L/m in clay at 2 %, about five times that at 10 %. The marks' floor is 0.5 L/m. So 2 % is a weak
  test and 10 % the stronger one.
- Prediction: mid-strip units receive about what they pass on, so the largest chain-against-strip differences are expected
  at the two ends (unit 1 loses soil water downslope with none arriving; water collects against the strip's closed
  downslope end in units 8–9) and to grow with the slope.
- Known, not tested here: by the mesh study's data, loam at F2 is within the mark of F3 on all 105 long-storm readings by
  the one-ratio estimate (at most 0.83 of the mark), level soil only; this was computed after that result was seen.

## 2. Constructions

### 2.1 The slope in the code

- Tilted frame: the rectangular mesh lies along the slope; x is distance along the slope (downslope positive), z is normal
  to it. Soil slope S = sinθ. Potential Φ = p + z·sqrt(1 − S²) − x·S in every face rule; the surface uses the same
  expression at z = 3 m. The unit, the fill, the materials and the meshes are unchanged in the frame.
- Two inputs: the soil slope S (default 0) and the sheet slope (default 0.02). The sheet's coefficient is
  sqrt(sheet slope) / n, computed with the operations of `curves.py` line 20, so that 0.02 gives today's `A_SHEET` bit for
  bit. In this package's read runs the sheet slope is set equal to S (a run setting).
- **Surface convention (a registered approximation).** The surface store's p_s stays what it is now: the sheet's depth
  normal to the ground, used directly for storage and for the sheet's discharge q = (sqrt(sheet slope) / n) h^(5/3). In a
  tilted frame the hydrostatic pressure head at the ground under a sheet of normal depth h is h·sqrt(1 − S²); the code
  takes it as h. At S = 0.10 that is 0.5 % in depth and about 0.8 % in discharge at a given pressure; at 0.02 it is 0.02 %.
  It is the same in strip and chain. The surface's potential is Φ_s = p_s + 3·sqrt(1 − S²) − x·S.
- **Rain** is unchanged: 0.5 m/d per metre along the slope, so a nine-metre strip receives 2,700 L/m at every slope.
- **ψ_b** stays the meters' value: the fill's lowest cell-centre pressure plus dz/2. Under slope the hydrostatic
  extrapolation to the fill's base would use dz/2·sqrt(1 − S²); the difference is under 2e-4 m at S = 0.10 on any of the
  meshes, against a 0.005 m mark. It is kept as a proxy so that `meters.py` stays frozen, and the record says so.
- x in a strip is the strip's x (0 to 9 m). x in a chain unit is its own (0 to 1 m); a constant offset per unit changes
  no flow in a closed unit.
- **Files.** `solver.py`, `meters.py`, `readrule.py` and `curves.py` stay byte-identical to 765a855. `model.py` may change
  only for the slope term and the sheet coefficient. `case.py`, `unitrun.py`, `chain9.py`, `strip9.py` and the driver may
  change for the inputs and the start state. If the builder finds that any frozen file must change, the build stops and
  the reviewer decides before any further code.

### 2.2 Start state

Constant Φ (a level water table, at rest): p = Φ0 − z·sqrt(1 − S²) + x·S with x the strip's x, and Φ0 chosen so that the
table is 0.35 m above the base (in z) at the strip's mid-length, x = 4.5 m; the surface stores start at the same Φ0. Chain
unit k starts from the strip's state over its own metre (x = k − 1 + its own x). The table's height above the base in the
frame then runs from 0.26 m to 0.44 m along the strip at 2 % and from −0.10 m (below the base: no saturated layer) to
0.80 m at 10 %.

### 2.3 Boundaries

Strip: sides and base closed, as now; soil water stops at x = 9 m. Chain units: closed sides and base, as now. Rain, the
sheet's outflow at the downslope edge and the transfer rule are unchanged.

### 2.4 Cases and runs

Soils and meshes: loam at F2, clay at F1 (per unit; a loam strip is 99,792 cells, a clay strip 24,948). Storms as
registered (long: 0.6 d rain, 0.3 d after; two-storm: 0.30 / 0.20 / 0.30 / 0.30 d). Step settings as registered.

| Cell | Soil | S | Storm | Strip | Chain |
|---|---|---|---|---|---|
| L2-long | loam | 0.02 | long | SS1 | SC1 |
| L10-long | loam | 0.10 | long | SS2 | SC2 |
| L2-two | loam | 0.02 | two-storm | SS3 | SC3 |
| K2-long | clay | 0.02 | long | SS4 | SC4 |
| K10-long | clay | 0.10 | long | SS5 | SC5 |
| K2-two | clay | 0.02 | two-storm | SS6 | SC6 |

Screens, chains only, at S = 0.10, long storm:

| Run | What | For |
|---|---|---|
| SC7 | loam chain at F1 | J3 (against SC2) |
| SC8 | clay chain at F2 | J3 (against SC5) |
| SC9 | loam chain at F2, half the largest step | J4 (against SC2) |
| SC10 | clay chain at F1, half the largest step | J4 (against SC5) |

Every run is alone on the machine, on mains power, with a cap of 7,200 s.

### 2.5 Order

1. Verification (§4, J1). No read run before it passes.
2. SS1 then SC1 (the loam strip at F2 has never run: its cost is the first unknown).
3. SS4, SC4; SS2, SC2; SS5, SC5.
4. SS3, SC3; SS6, SC6.
5. SC7, SC8, SC9, SC10.

## 3. Observables

As 48e5bd2 §3, read at the same times: per unit F, C + I, the surface water passed on, gross X out at every reading time;
S_f max, ψ_b max, t95; at the end, the outflow at every reading time, the peak, t10, t50, t90 (crossings against the
comparator's final). Marks as 48e5bd2 §3, the comparator being the strip in J2, the finer mesh in J3 and the registered
step in J4. A missing, null (other than t95's "not reached") or non-finite required reading fails its gate.

Reported, not gated:

- per plane of each strip, the net and gross subsurface flow by the event's end (the strip's planes at x = 1 … 8 m);
- per unit, the change of soil water over the event in strip and chain;
- per cell, the chain against the level chain of the archive where one exists at the same soil, mesh and storm (loam long
  F2: C6; clay long F1: C3; clay two-storm F1: C4), as differences in the gated readings. This is the combined change of
  the soil's gravity term, the start state's pressure and storage along the strip and, at 10 %, the sheet's routing; it
  does not isolate the subsurface slope;
- bin 6 per unit, for the chains and, if the builder adds the strip's bins, for the strips; if not, said so;
- wall time, steps, failed attempts, fallback uses, smallest step after a failed attempt, landing shares, per run and unit.

## 4. Gates and outcomes

| Gate | Applies to | Rule |
|---|---|---|
| J0 validity | every completed verification and read run that has a balance | H0 of 48e5bd2, with the slope term in every flow that enters a balance: unit and fill balances, the strip's unit regions with the subsurface flows through both planes, every transfer, the chain balance; each within its registered tolerance. For a constructed run with no input (J1 d, f, g) the tolerance is absolute: 1e-6 L/m per metre of domain length. A capped or interrupted run has no J0 reading: it is not complete (J5), which is not a failed balance |
| J1 verification | before any read run | (a) Regression at S = 0 with the sheet at 0.02: N1, N5, N6 at F1, the chain C1 and the strip S1 reproduce the archive identically, by the comparison contract of 48e5bd2 §9 (every saved array, every step column and every summary value except the environmental fields that contract excludes: wall times, costs, timestamps), extended to every unit of C1 and to S1's arrays and summary. (b) The suite and V1–V7 pass. (c) The sheet coefficient at 0.02 equals `A_SHEET` bit for bit. (d) Rest: from §2.2's start at S = 0.10 with no rain, a unit and a three-unit strip stay at rest for 0.9 d (largest change of p and largest cumulative flow through any plane or boundary under tolerances named in §9). (e) Hand values at S = 0.10, to rounding, each with its sign: the flux between two cells with equal p, T·kr·S·Δx along x (downslope) and T·kr·sqrt(1 − S²)·Δz along z (downward); the top exchange between a surface store and its cell, with the sqrt(1 − S²) half-cell term; the sheet's discharge for a given depth, (sqrt(0.10) / n) h^(5/3), in the residual and in the surface projection, which must agree with each other; the analytic Jacobian against finite differences at S = 0.10 on a wet state; and the strip's plane meters on a constructed state with a known non-zero gradient across a plane (gross each way, net, and the two adjoining unit regions' signs, against the sum of the hand face fluxes). (f) Mirror, subsurface only (no rain, a dry surface, a non-rest start): a unit with slope −S and the mesh and start mirrored in x reproduces the unit with slope S, mirrored. (g) Relaxation: a closed unit started from a table parallel to the surface relaxes toward constant Φ; the range of Φ falls at every sampled time and ends under a tolerance named in §9. (h) Start state: chain unit k's start equals the strip's over the same metre. (i) T1 of 48e5bd2 (a unit fed by a series) at S = 0.10 passes its transfer check. §9 fixes every tolerance, mesh and duration of (d)–(i) before any of them runs; each verification run is capped at 1,800 s |
| J2 chain against strip | each cell | every gated reading of every unit and of the end within its mark; and the tail screen of 48e5bd2 (per observable, max e over units 7–9 ≤ 2 max e over units 3–5, or every e of units 3–9 ≤ 0.25). The record states which condition each observable passes by |
| J3 mesh screen | L10-long, K10-long | every gated reading of the chain at the working mesh within the mark of the chain at the other level (loam: F2 against F1, comparator F2; clay: F1 against F2, comparator F2). A two-level screen: it cannot show a trend |
| J4 step screen | L10-long, K10-long | every gated reading of the half-step chain within a quarter of the mark of the chain at the registered step |
| J5 completion | every read run | completes under its cap; no step under 1e-7 d after a failed attempt |
| J6 cost | SC1–SC6 | the chain's process wall time, run alone, at most 600 s for a long storm and 1,200 s for a two-storm |

If J1 fails or cannot be finished within its budget, the package's outcome is **Verification failed**; no read run starts
and no cell has an outcome.

Outcome per cell, first row that applies:

| Outcome | Condition |
|---|---|
| Incomplete | the cell's strip or chain (or, for the two 10 % cells, a screen run) is missing, capped, fails J0 or fails J5 |
| Chain fails | J2 fails |
| Mesh or step dependence not excluded | (10 % cells only) J3 or J4 fails |
| Too slow | J6 fails |
| Pass | all gates that apply pass |

The record gives the six outcomes as a table. Per soil and slope it also states: loam 2 % and clay 2 % "Pass" only if both
their long and two-storm cells pass. There is no single overall word.

What a Pass means: at that soil, slope and storm, a chain of nine closed units reproduces the strip of the same code at
the same mesh within the marks, from a level water table. A Pass at 2 % has no mesh or step screen under slope.

## 5. What this test cannot show

- The start is a level table at rest. A table that follows the ground, with steady downslope flow before the storm, is
  not tested; nor is a seepage face or an open downslope end.
- The strip's downslope end is closed; the last units carry that end's effect in both the strip and the comparison.
- Both sides of J2 are the same code at the same mesh. The strip is neither mesh- nor step-checked. Nothing here is checked
  against another code: ParFlow's archives are level.
- J3 is a two-level screen at one slope and one storm; the loam mesh study's result (level soil) is not repeated under
  slope. The tail screen bounds growth over nine units only.
- 2-D, one spacing, one fill geometry, one rain rate, nine units, two slopes.
- The surface convention of §2.1 is a small-slope approximation (0.5 % in depth at 10 %), and ψ_b is a proxy.
- As in 48e5bd2 §5: this tests the decomposition on selected totals. It does not establish the split of the intake between
  the channel's top and the soil, it validates no field model, and it does not repair the solver trial's registered Fail or
  its remaining qualifications, nor the chain test's and the mesh study's outcomes.
- The slope term is new code, verified by J1's constructed checks and by no independent solution.

## 6. Stop rules

1. No tracked file is edited or committed while a run is going.
2. Gates, marks, readings, the order and the outcome tables are frozen at this commit; §9 may add detail and may not relax
   them. **The numerical implementation is frozen at the commit of the accepted §9:** `model.py`, `solver.py`, `curves.py`,
   `meters.py`, `case.py`, `unitrun.py`, `series_runon.py`, `chain9.py` and `strip9.py` in everything that sets equations,
   forcing, start state, transfer or stepping. Verification and every read run use that commit. A later correction to
   tooling (the driver, caps, readers, tables) is allowed between runs, committed alone. A later change to the solution
   ends the package: results before it stand as they are, and nothing run after it replaces a registered outcome. The reader and gate code is committed and accepted by the reviewer before the first read run; after that it may be
   corrected only to implement this page as written, the committed form kept, both forms run, both classifications
   reported, and the reviewer states which follows this page before the record is accepted.
3. Caps: 7,200 s per read run, one attempt; the cap is passed to the chain's own deadline (a test shows it). Projections,
   fixed here, from process wall times w: SS1 none (unknown; it runs under the cap); SS2 = w(SS1); SS3 = 1.5 w(SS1);
   SS4 = 1,540 s; SS5 = w(SS4); SS6 = 2.2 w(SS4); SC1 = 450 s; SC2 = w(SC1); SC3 = 1.45 w(SC1); SC4 = 456 s; SC5 = w(SC4);
   SC6 = 1.95 w(SC4); SC7 = 0.2 w(SC2); SC8 = 4 w(SC5); SC9 = 2 w(SC2); SC10 = 2 w(SC5). If the run a projection rests on
   was capped, the projection is 7,200 s. Before each launch: if the run's projection is over 3,600 s, the builder stops and
   the reviewer asks Arik before that run. If SS1 is capped, the loam cells are Incomplete and the clay cells proceed.
4. If J0 fails in any completed run, or J1 fails, the package stops and the reviewer reports to Arik: a failed balance
   may be a code error. A capped run is not a J0 failure (§4).
5. A cell's failure of J2–J6 does not stop the other cells.
6. At most one diagnosis round, named by the reviewer before it runs, within the budget; it changes no outcome.
7. Runs done before §9 is accepted, and whole read cases run as smoke, are forbidden. If one happens, the builder stops
   and the reviewer reports it to Arik before any read run continues; the record states it beside J5 and J6.

## 7. Budget

Read runs: 36,000 s of summed process wall (10 h), which also pays for capped runs and for the diagnosis round.
Verification: 7,200 s. A launch is refused if the time used plus the run's cap exceeds the budget; the reviewer then asks
Arik. The sixteen caps sum to more than the budget: completion of every cell is not guaranteed by it. Expected, from the level runs: clay strips about 1,540 s (long)
and 3,420 s (two-storm); chains 450–870 s; loam strips at F2 unknown (the builder's guess, 600–900 s for the long storm).
Build: two days.

## 8. Conduct

- The reviewer reads `model.py`'s diff line by line before accepting §9, and checks J2 for at least two cells from the raw
  series independently of the reader.
- Codex reads this registration before its commit and the record before its acceptance.
- Record: `validation/sanity/unitchain_slope__<date>.md`, the registered outcomes first; a STATUS §5 line worded by the
  reviewer.
- Nothing is pushed unless Arik asks.

## 9. Build addendum

(the builder's, pids-03, 2026-12-21. Accepted by the reviewer (pids-5d) on 2026-12-21, after their line-by-line read of
`model.py`'s diff, with two changes for independence (A, B below), both made; the rulings are written in.)

### 9.1 The code

The code, its tests and this section are one commit, made with nothing running. That commit freezes the numerical
implementation (§6 rule 2). Before it, nothing had run except the unit tests.

- **Frozen files, unchanged:** `solver.py`, `meters.py`, `readrule.py` and `curves.py` are byte-identical to 765a855.
  `series_runon.py` is unchanged since a917594. No frozen file had to change.
  - `meters.py` takes the model's own flows (F, e, q), so the slope enters every metered flow and balance through them.
  - It reads `model.z` only as geometric depth (the deep cells, the admissibility's depth). `model.z` therefore stays the
    geometric z.
  - ψ_b stays the registered proxy (§2.1).
- **`model.py`** (36 lines of diff; the slope term and the sheet coefficient only):
  - Inputs: `slope` (S = sinθ, default 0) and `sheet_slope` (default `curves.SLOPE`, 0.02).
  - New arrays: `x` (cell-centre x), `cos` = sqrt(1 − S²), `A_sheet` = sqrt(sheet slope) / n (the operations of
    `curves.py` line 20), `elev` = z·cos − x·S for the cells, `elev_s` = 3·cos − x·S for the surface, and `elev_b` =
    0·cos − x·S for V5's held head.
  - Replaced: z by `elev` in the face rule; 3 m by `elev_s` in the top exchange; z and 3 m in the projection's g0; V5's
    head; `cv.sheet` by `self.sheet` (the same expression with the model's coefficient); `cv.A_SHEET` by `self.A_sheet` in
    the projection.
  - At S = 0 every new term is exact: cos = 1.0, z·1.0 − x·0.0 = z, 3·1.0 − x·0.0 = 3.0.
- **`case.py`:** `initial_state(model, x0=0.0)` gives §2.2's start from the coordinates alone (change A): c = sqrt(1 − S²)
  computed in `case.py`, Φ0 = 0.35·c − 4.5·S, p = Φ0 − z·c + (x + x0)·S in the cells and Φ0 − 3·c + (x + x0)·S at the
  surface. It does not read the model's elev, elev_s or cos. x0 is the model's offset in the strip's x. At S = 0 it is
  Z_WT − z and Z_WT − 3 m, bit for bit (a test).
- **`unitrun.py`:** `slope`, `sheet_slope` and `x0` go to the model and the start, and are recorded in `settings.json`.
  New options `--slope`, `--sheet-slope`, `--x0`.
- **`chain9.py`:**
  - Every unit takes the chain's slope and sheet slope, and unit k gets x0 = k − 1. `chain.json` records both slopes.
    New options `--slope`, `--sheet-slope`.
  - **`h0_chain` now takes each unit's own start storage.** It used one start for all nine units, which is right only on
    a level soil. A `chain.json` without the slope fields (every archived chain) reads as level with the sheet at 0.02. At
    S = 0 every unit's start is the same, so archived chains read as before (a test).
- **`strip9.py`:** `slope` and `sheet_slope` go to the model, whose x is the strip's (0 to 9 m); the start uses x0 = 0. They
  are recorded in `settings.json`. New options `--slope`, `--sheet-slope`.
- **New files:**
  - `slope_runs.py`: the driver.
  - `verify_slope/slope_verify.py`: J1's constructed runs.
  - `verify_slope/check.py`: J1's checker, with the tolerances of §9.3.
- **Tests:** 50 new, in `tests/test_slope_model.py` (17), `test_slope_start.py` (12), `test_slope_runs.py` (6),
  `test_slope_check.py` (8) and `test_slope_driver.py` (7). The suite has 316 tests, and all pass.

### 9.2 Choices the registration leaves to the builder, with the reviewer's rulings

1. **The start state.** Draft 1 built it from the model's own gravity term, so (d)'s rest would have held by construction
   even with a wrong term. **Ruling: replaced by change A** (§9.1, `case.py`). A test corrupts the model's elev, elev_s and
   cos and requires a byte-identical start. Since then, the start at rest in the model's potential is a cross-check of the
   model's gravity term against the coordinates (a test). **Ruling:** chain unit k's start equal to the strip's over metre k
   within 1e-12 m (not bit for bit; the strip's x is a sum over the tiles) is accepted as (h)'s meaning.
2. **The ParFlow-like mode takes the slope term too** (the same face rule). No run of this package uses that mode.
3. **After a capped SS1, the driver launches no further loam run.** It enters SC1, SS2, SC2, SS3, SC3, SC7 and SC9 in the
   ledger as withheld. This is my reading of §6 rule 3 ("the loam cells are Incomplete"). The clay runs proceed.
4. **Two conditions stop the driver before a launch, and the reviewer then asks Arik** (§6 rule 3, §7):
   - the run's cap does not fit what is left of its budget;
   - the run's projection is over 3,600 s.

   A projection that rests on a capped or unrun run is 7,200 s.
5. **Every run, verification included, is alone and one at a time.** It runs on mains power and from a clean tree, as the
   registration's read runs do.
6. **The strip's bins are not added (§3).** The record will say so.

**Rulings:** (2)–(6) accepted. `h0_chain` taking each unit's own start is accepted.

### 9.3 J1: runs, meshes, durations and tolerances (fixed here; checked by `verify_slope/check.py all`)

**Ruling:** the tolerances, meshes and durations below are accepted and fixed. If (d), (f) or (g) fails, that is a J1
failure, reported to Arik; it is not a tolerance to retune.

Each verification run is capped at 1,800 s, against the 7,200 s verification budget. There are 18 runs; my estimate is under
2,500 s in all. Except for the regression runs and V1–V7, every run has the sheet slope at 0.10. J1 passes only if every item
passes.

- **(a) Regression, at the defaults (S = 0, sheet 0.02), through the new code.**
  - Runs: N1, N5 and N6 at F1 (`case.py`); the chain C1 (loam long F1; every unit); the strip S1 (loam long F1).
  - Comparison: `compare.identity` against the archives (N: `~/parflow-runs/unit2d/N`; C1 and S1:
    `~/parflow-runs/unit2d_chain`). It compares every saved state array and failed iterate, every step column, every series
    array and every summary value. It excludes wall_s, cost, ended, kind, checkpoints and source, and allows extra fields.
  - Each run also has its H0 (`h0_unit`, `h0_chain`, `h0_strip`).
  - Before any run, a unit test already compares the new `model.py` at S = 0 and 0.02 with 765a855's `model.py` loaded
    from git: residual, Jacobian, fluxes and projection, bit for bit. It covers the tiny and F0 meshes, both modes, with and
    without run-on, and V5's held head.
- **(b) The suite and V1–V7.** `verify/verify_all.sh` must exit 0 and print "verify done".
- **(c) The sheet coefficient** (a test): at 0.02 it equals `A_SHEET` bit for bit (`float.hex`).
- **(d) Rest.**
  - Setup: §2.2's start at S = 0.10, no rain, 0.9 d in nine phases of 0.1 d, through the read runs' own code (`unitrun.run`,
    `strip9.run`).
  - Runs:
    - units, loam F2 and clay F1, each at x0 = 0 (the table 0.10 m below the base at x = 0: no saturated layer) and
      x0 = 8 (the table 0.80 m above the base at x = 9);
    - three-unit strips, loam F2 and clay F1 (x from 0 to 3 m).
  - Tolerances, at every 0.1 d:
    - |p − p_start| ≤ 1e-9 m in every cell and surface store, and at the end;
    - every cumulative flow the meters record ≤ 1e-8 L/m. For a unit: Q, C, I, I_ch, Xout, Xin, Xnet, the applied run-on,
      column 0 and every bin. For a strip, per unit: C, I, the four X parts, Xnet and the water passed on; per plane: the
      surface flow and the subsurface flow each way; and the outlet.
  - J0, absolute: unit and fill ≤ 1e-6 L/m. For a strip: the domain ≤ 3e-6 L/m, and every unit region and fill ≤ 1e-6 L/m.
- **(e) Hand values at S = 0.10** (tests):
  - the x-face and z-face flux between equal pressures, to 1e-12 relative, with their signs;
  - the top exchange with the sqrt(1 − S²)·dz/2 half-cell, to 1e-12, into the ground;
  - the sheet's discharge (sqrt(0.10)/n)·h^(5/3) in the residual, to 1e-14. The projection's result zeroes the residual's
    surface rows (to 1e-12·dx), and its root and discharge equal the residual's (to 1e-12);
  - the Jacobian against central differences on a wet state (rtol 1e-5), both modes, both soils;
  - the strip's plane meters on a three-unit strip at equal p, against the summed hand face fluxes (gross each way and net,
    to 1e-12). Unit 1's region loses the water, unit 2's passes it on (to 1e-12 of the flow) and unit 3's gains it.
- **(f) Mirror, subsurface only.**
  - Setup: no rain, no run-on, a dry surface. The start is a table parallel to the surface at z = 0.35 m,
    p = sqrt(1 − S²)·(0.35 − z), which is not at rest.
  - Runs: the unit at S = +0.10 against the unit on the mirrored mesh (dx reversed) at S = −0.10, loam F2 and clay F1.
    Each runs 0.5 d in fixed steps of 0.0025 d (dt_start = dt_max), with the state at every 0.1 d.
  - Tolerances, at every 0.1 d: |p − mirrored p| ≤ 1e-6 m in every cell and surface store; C, I, Xout, Xin, Xnet, Q and the
    change of storage ≤ 1e-6 L/m. Both runs complete, and J0 ≤ 1e-6 L/m for each.
  - Also a test: the mirrored unit's residual at the mirrored state is the mirrored residual (rtol 1e-9).
- **(g) Relaxation.**
  - Setup: a closed unit at S = 0.10 with no rain. The start is a table parallel to the surface, 0.15 m below it
    (z = 2.85 m, p = sqrt(1 − S²)·(2.85 − z)). Loam F2 and clay F1, 3 d, sampled at 0.01, 0.03, 0.1, 0.3, 1 and 3 d.
  - Rule: the range of Φ over every cell (soil and fill) falls at every sample while it is over 1e-6 m. The checker
    computes Φ = p + z·sqrt(1 − S²) − x·S from the mesh's coordinates with its own expression (change B), not from the
    model's gravity term; the parallel starts compute sqrt(1 − S²) themselves (a test). Once it
    is at or under 1e-6 m, it stays there. At 3 d it is at most 1e-3 m, 1 % of the start's (about 0.1 m). J0 ≤ 1e-6 L/m.
  - Why the table is near the surface: with the table deep (0.35 m above the base), the dry upper 2.6 m (loam kr about
    6e-5 at −2.65 m) would keep its lateral differences of Φ for years. Near the surface the column is wet; my estimate
    (not a run) is that it relaxes within hours to a day.
  - Why the floor: the solver stops at a scaled residual of 1e-8, so changes of that order are noise.
  - A sign error in the slope term would leave a range near 0.2 m.
- **(h) Start state** (a test): chain unit k's start equals the strip's over metre k, to 1e-12 m. It covers F0 and F1 at
  S = 0.02 and 0.10, cells and surface.
- **(i) T1 at S = 0.10.** Units at loam F2 and clay F1, at x0 = 1, fed by the trial's feed (0.25 m²/d during rain), long
  storm. H0 with the transfer: the applied run-on against the feed within 0.01 L/m at every source step end, and the
  balances within 0.1 % of rain plus run-on.

### 9.4 What has run

Only the unit tests have run. To test the checker, the suite runs J1's scripts for at most 0.03 d on F0 (kind test). I read
pass or fail from them, not their values.

### 9.5 The reader and gate code (J0, J2–J6)

It is not written yet. After J1, it will be written with its tests, then committed and accepted before the first read run
(§6 rule 2).

### 9.6 Lapses in the build (to be stated in the record, the reviewer's ruling)

- `verify_slope/slope_verify.py` was written before its test. The test (`test_slope_check.py`) followed before any run of
  the script.
- Four errors in my own tests were found and corrected before the code they test first ran:
  - the budget arithmetic in a driver test;
  - a command-line test whose `runpy` approach intercepted nothing, so it would have started a real run;
  - an assumed count of 16 surface columns, where F0 has 21;
  - an approximate expected value for the relaxation's start range.

## 10. Codex's read of this registration

Refused as written; eight findings, all taken. Codex confirmed the tilted-frame potential, the rest state and §2.2's table
heights (0.259982–0.440018 m; −0.102267–0.802267 m), that `solver.py` holds neither gravity nor the sheet coefficient, and
that the balance and transfer parts of `meters.py` take the model's own fluxes.

| Finding | Taken in |
|---|---|
| The surface needs a pressure–depth convention under slope; rain's meaning | §2.1 (registered approximation; rain per metre along the slope), §5 |
| J1 could miss a wrong sheet coefficient, the top exchange, the projection and the plane meters; the mirror test cannot mirror a one-way sheet | §4 J1 (e), (f) |
| J0's relative tolerance is zero for no-input runs; no terminal status for failed verification | §4 J0; "Verification failed" |
| The numerical implementation was not frozen between read runs; disclosure alone excused smoke runs | §6 rules 2 and 7 |
| ψ_b's dz/2 is a level-frame term in the frozen meters | §2.1 (kept as a proxy, size stated), §5 |
| Forecasts, cap precedence and the budget's payer not unique; the chain's own deadline | §4 J0, §6 rules 3 and 4, §7 |
| "Bit for bit" included wall times and timestamps | §4 J1 (a) |
| §5 dropped the parent's limits; the archive comparison is a combined change | §5, §3 |

Codex did not read the text after these changes.

## 11. Amendment 1: two verification tolerances (2026-12-21, after the result)

- **What happened.** The verification (J1, 18 runs, 891 s, code at fa1e52a) failed by the tolerances first registered.
  Under §6 rule 4 the package stopped and the reviewer reported to Arik. No read run had started.
- **Set after the values were seen.** This amendment was written with every J1 value known
  (`~/parflow-runs/unit2d_slope/j1_check.json`). Under it, all 18 runs pass. It turns J1 from a fail into a pass. The
  record states both verdicts: as first registered, **J1 fails**; as amended, the re-read's result.
- **Approval.** Arik, 2026-12-21: "Yes proceed as recommended", his answer to the reviewer's question "May I amend the two
  verification tolerances as in option 1 and let the sixteen test runs proceed once the re-read passes?", asked after the
  reviewer told him the amendment is post hoc and that all 18 existing runs pass under it.
- **The two changes.**
  1. J0 for the constructed runs with no input and with flow, J1 (f) mirror and (g) relaxation: the absolute tolerance on
     the unit and fill balances is **1e-3 L/m** (was 1e-6 L/m). Measured: at most 2.27e-4 L/m (clay relaxation, fill);
     1.47e-4 L/m (loam relaxation, fill); 1.45e-5 and 9.5e-6 L/m (mirror, unit).
  2. J1 (g): the floor on the range of Φ is **1e-5 m** (was 1e-6 m), in both places the rule names it ("while it is
     over" and "once it is at or under"). Measured: clay's range stops at 2.0e-6 m; loam's reaches 9.3e-7 m.
- **What does not change.**
  - J1 (d) rest keeps J0 ≤ 1e-6 L/m (3e-6 L/m for a strip's domain). It passed: flows at most 3.7e-15 L/m.
  - J1 (f)'s agreement tolerances (1e-6 m, 1e-6 L/m; measured 1e-13 m and 5e-13 L/m), (g)'s limit at 3 d (1e-3 m), and
    (a), (b), (c), (e), (h), (i).
  - J0 for the read runs and for every run with input: H0's relative tolerances, as registered.
  - Gates J2 to J6, the outcomes, the stop rules, the budget and the frozen implementation (fa1e52a). The amended checker
    is tooling; `model.py`, `solver.py`, `case.py`, `meters.py`, `readrule.py` and `curves.py` do not change.
- **Why these values (the reviewer's reading, not tested by a run).** The first tolerances were the reviewer's, set
  without a check against the solver's stopping rule. Newton stops at a scaled residual of 1e-8 per step; a relaxation
  run takes over a thousand steps and the unit holds several hundred L/m, so a summed balance error of order 1e-4 L/m
  and a Φ range that stops near 1e-6 m are what that stopping rule allows. 1e-3 L/m is 0.2 % of the smallest volume
  mark (0.5 L/m). This reading has not been tested (for example by a run at a tighter stopping tolerance); a slope-term
  error small enough to hide under these limits is not excluded by (f) and (g)'s balances. The checks that do not
  depend on either tolerance are (a) the level regression, (d) rest, (e) the hand values and (f)'s mirror agreement.
- **Conduct.** Nothing was running when this was committed. The builder changes only the checker's two tolerances
  (one commit, nothing else), re-reads the same 18 runs without rerunning them, and reports both verdicts. No read run
  starts before the reviewer accepts that re-read and the reader and gate code for J0 and J2 to J6.
