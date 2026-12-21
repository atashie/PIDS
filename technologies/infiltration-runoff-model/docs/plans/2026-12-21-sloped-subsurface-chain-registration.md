# Registration: a sloped subsurface, chain of in-house units against an in-house strip (2026-12-21)

- Written by the reviewer (pids-5d). Approved by Arik, 2026-12-21 ("I confirm, please proceed", his answer to the
  reviewer's question: "Do you confirm the two relayed decisions, and may I register the sloped test with slopes of 2 %
  and 10 % and a closed downslope end?"). The two decisions he confirmed: loam's working mesh is F2 and clay's stays F1; the
  next package is a sloped subsurface, chain against strip.
- It follows the chain test (registration 48e5bd2, record a917594) and the loam mesh study (registration 0aebcd9, record
  4d15e43). Terms, constructions (STRIP-9, CHAIN-9, the transfer rule), observables, marks, reading times and gates H0, H2
  and H5 are those of 48e5bd2 unless this page says otherwise.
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

(the builder's; accepted by the reviewer before any verification or read run)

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
