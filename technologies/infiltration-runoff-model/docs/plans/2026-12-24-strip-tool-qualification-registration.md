# Registration: the strip as the design tool, first qualification (2026-12-24)

- Written by the reviewer (pids-5d). Arik's decisions it rests on:
  - 2026-12-23, to the reviewer's question "Which do you want: the strip as the design tool, or two-way coupling in the
    chain?": "Strip as the design tool first".
  - 2026-12-24, three answers to the reviewer's questions: the strip must cover a slope length of "About 30–40 m"; the
    downslope end is "Closed, plus a sensitivity check"; the first version varies "Soil, slope, storm only".
  - Earlier, still in force: totals only (2026-12-19); loam at F2, clay at F1 (2026-12-21); 36 hours per storm and site
    (2026-12-17). Relayed by the builder and not restated to the reviewer: slopes up to about 10 %.
- It follows the sloped test (registration 68de303 with amendment 1, record 30f3421) and its supplements (registration
  a6e9f80, record c3c6e84). Terms, the unit, the slope's construction, the storms, observables, marks, reading times and
  the balance gate are those of 68de303 and 48e5bd2 unless this page says otherwise.
- Gates are fixed here before any code. The builder (pids-03) builds nothing before this page is committed, and runs
  nothing before the build addendum (§9) is accepted by the reviewer.
- Several runs are projected over 3,600 s. **No run starts before Arik has approved the run table of §3.**
- Codex read the first text; its changes are in §10.

## 1. Question

The chain of closed units reproduces the strip only for loam at 2 % (record 30f3421). Arik chose the strip itself as the
first design tool. The strip has run at nine units (9 m). It has no mesh or step check under slope, it has never run
longer than nine units, its downslope end is closed, and no run so far compares a strip with features against the same
ground without them.

Five parts, per soil (loam at F2, clay at F1), all with the long storm:

- **A. Mesh and largest step.** At nine units and 10 %, are the strip's gated readings within the marks against the other
  mesh level, and within a quarter of the marks against half the largest step?
- **B. Length.** Does the strip complete, with its balances and all its readings, at 18 units (10 %) and at 36 units (2 %
  and 10 %), and what does it cost?
- **C. The downslope end.** With the subsurface open at the downslope end, how many units from that end change by more
  than a mark? Descriptive.
- **D. The features' effect.** At nine units, how do the site totals differ between the strip with its fills and the
  same strip with the fills' cells made of the surrounding soil? Descriptive.
- **E. The start table.** At nine units and 10 %, how much do the site totals, and the features' effect, change when the
  start table is 0.20 m lower? Descriptive.

Only parts A and B carry an outcome word. Parts C, D and E describe.

Stated before any run:

- Expected cost. The solver factors one sparse matrix per iteration. If the cost per step grows as the cell count to the
  power 1.5 and the step count does not change, a strip of 36 units costs 8 times a strip of nine: about 4,900 s in loam
  and 15,000 s in clay. This is a guess. The growth of the whole run's wall time is measured from 9 to 18 units before
  any 36-unit run; that measure includes the changed start, steps, iterations and failures, not the factorisation alone.
- Expected end effect. In the clay strips the mean base table rose about 2 m at units 8–9 by the event's end (record
  c3c6e84). The reviewer expects the open end to change the last few units of clay by more than a mark and loam by less.
- Expected feature effect: not stated. The reviewer has no basis for a number.
- Not known: whether the step count grows with length; whether 16 GB of memory holds the 36-unit loam strip (399,168
  cells).

## 2. Constructions

### 2.1 The strip of N units

- STRIP-N: N units in one domain, x from 0 to N m along the slope, a fill in each unit, as STRIP-9 (`strip9.py` takes the
  number of units). Sides and base closed; the surface closed at x = 0, with the kinematic outlet at x = N m. Soil slope
  S, and the sheet's slope equal to S, as 68de303 §2.1 with its surface convention.
- Meshes per unit: loam F2, clay F1. Step settings as registered (largest step 0.0025 d, stall 1e-7 d, stop 1e-8).
- Storm: the long storm (0.6 d of rain at 0.5 m/d, then 0.3 d). Rain is per metre along the slope: 300 L/m per unit.

### 2.2 Start state

A level table at rest (constant potential), anchored so that the last nine units start as the tested nine-unit strip did.
With c = sqrt(1 − S²) and Φ0 = 0.35·c − 4.5·S (today's value):

- cells: p = Φ0 − z·c + (x − (N − 9))·S. In the strip's own coordinates the constant potential is
  H_N = Φ0 − (N − 9)·S. For N = 9 this is the start of 68de303, unchanged.
- surface stores: at the same potential H_N, p_s = H_N − 3·c + x·S (for N = 9, today's surface start).
- The table's height above the base is 0.35 + (x − (N − 4.5))·S / c. It is 0.35 m at x = N − 4.5 m for every N and S.
- Consequences, stated here:
  - at the downslope end the table is 0.440 m above the base at 2 % and 0.802 m at 10 %: the slope changes the start's
    wetness, as in 68de303;
  - at x = 0 the table is 2.82 m below the base for N = 36 at 10 %, 0.28 m below it for N = 36 at 2 % (it crosses the
    base at x = 14.0 m), and 1.01 m below it for N = 18 at 10 %. Where the table is below the base the whole column starts
    unsaturated, at hydrostatic suction;
  - the level of the table is a chosen start storage. Other levels are equally at rest. Part E measures one other level
    at nine units.
- Part E's start: the same with 0.35 replaced by 0.15 (the table 0.20 m lower in z everywhere), cells and surface.

### 2.3 The open downslope end (part C)

For each soil cell i of the last column (width Δx, height Δz_i, centre height z_i, saturated conductivity K_i of its own
material), with h = Δx / 2 and outward (downslope) flow positive:

- outside pressure at the face, held fixed for the whole run: p_b = Φ0 − z_i·c + 9·S (the start's own pressure at the
  face x = N m; its potential is H_N);
- potential difference: ΔH = p_i − p_b + S·h;
- flow: Q_i = (K_i·Δz_i / h) · ½·(kr(p_i) + kr(p_b)) · ΔH, with kr of the cell's own material. This is the in-house
  arithmetic-mean rule of the interior faces (`model.py`, mode "inhouse"), over half a cell, with no outside unknown and
  no second resistance.
- The cell's residual gains +Δt·Q_i; the Jacobian's diagonal gains Δt·(K_i·Δz_i / h)·[½(kr(p_i) + kr(p_b)) +
  ½·kr′(p_i)·ΔH].
- Water may leave or enter, in saturated and unsaturated rows. The surface is unchanged (the sheet leaves through the
  kinematic outlet). The base and the upslope side stay closed. No fill touches this face.
- Meters: per face and accepted step, the outward and the inward volume are summed apart before any aggregation, so
  that counterflow is kept. B_out and B_in are the gross sums; B = B_out − B_in.
- This is a fixed-pressure reservoir at the start's table just outside the end. It is not a seepage face and not a
  drain. The record says so.

### 2.4 The control without features (parts D and E)

The same strip, mesh, start pressure, slope and storm, with the fills' cells given the surrounding soil's material
(`Model(channels=False)`), so that no fill exists. The surface, the outlet and the rain are unchanged. Fill readings (F,
C + I, S_f, ψ_b, t95) do not exist for a control; its readings are the site totals and the outlet's.

### 2.5 Files and the freeze

- One build, before any run: the anchor of §2.2 and the table height as inputs whose defaults reproduce today's start;
  the open end of §2.3 as an option that is off by default; the control of §2.4 through the strip's driver and meters; a
  largest-step input for the strip's launch path.
- `solver.py`, `meters.py`, `readrule.py` and `curves.py` stay byte-identical to fa1e52a. `model.py` may change only for
  the open end's flow and its Jacobian entries. `case.py`, `strip9.py` and the driver may change for the inputs above and
  the meters.
- If the builder finds that another frozen file must change, the build stops and the reviewer decides before any further
  code.
- The numerical implementation is frozen at the commit of the accepted §9. Every run of this package uses it.

## 3. Runs

Every run is alone on the machine, on mains power, from a clean tree, one attempt, long storm.

Caps: 10,800 s for strips of nine units, except A2 at 21,600 s; 14,400 s for 18 units; 28,800 s (8 h) for 36 units. The
8 h is this package's target for a 36-unit run. It is not Arik's allowance, which is 36 h per storm and site.

| Order | Run | Part | Soil, mesh | Units | S | What | Compared with | Projection [s] |
|---|---|---|---|---|---|---|---|---|
| 1 | A1 | A | loam F1 | 9 | 0.10 | other mesh level | SS2 | 130 |
| 2 | A3 | A | loam F2 | 9 | 0.10 | largest step 0.00125 d | SS2 | 1,230 |
| 3 | D1 | D | loam F2 | 9 | 0.10 | control, no features | SS2 | 620 |
| 4 | D2 | D | clay F1 | 9 | 0.10 | control, no features | SS5 | 1,870 |
| 5 | D3 | D | loam F2 | 9 | 0.02 | control, no features | SS1 | 620 |
| 6 | D4 | D | clay F1 | 9 | 0.02 | control, no features | SS4 | 1,770 |
| 7 | E1 | E | loam F2 | 9 | 0.10 | table 0.20 m lower, features | SS2 | 620 |
| 8 | E2 | E | clay F1 | 9 | 0.10 | table 0.20 m lower, features | SS5 | 1,870 |
| 9 | E3 | E | loam F2 | 9 | 0.10 | table 0.20 m lower, control | E1, D1 | 620 |
| 10 | E4 | E | clay F1 | 9 | 0.10 | table 0.20 m lower, control | E2, D2 | 1,870 |
| 11 | C1 | C | loam F2 | 9 | 0.10 | open end | SS2 | 620 |
| 12 | C2 | C | clay F1 | 9 | 0.10 | open end | SS5 | 1,870 |
| 13 | B1 | B | loam F2 | 18 | 0.10 | length | – | 1,740 |
| 14 | B2 | B | clay F1 | 18 | 0.10 | length | – | 5,290 |
| 15 | A4 | A | clay F1 | 9 | 0.10 | largest step 0.00125 d | SS5 | 3,740 |
| 16 | A2 | A | clay F2 | 9 | 0.10 | other mesh level | SS5 | 7,500 |
| 17 | B3 | B | loam F2 | 36 | 0.10 | length | – | 4,930 |
| 18 | B5 | B | loam F2 | 36 | 0.02 | length | – | 4,970 |
| 19 | B4 | B | clay F1 | 36 | 0.10 | length | – | 14,960 |
| 20 | B6 | B | clay F1 | 36 | 0.02 | length | – | 14,120 |
| 21 | C3 | C | loam F2 | 36 | 0.10 | open end | B3 | 4,930 |
| 22 | C4 | C | clay F1 | 36 | 0.10 | open end | B4 | 14,960 |

- The projections sum to 90,850 s (25.2 h). What they rest on, from the ledger's process wall times: SS1 622 s, SS2
  616 s, SS4 1,765 s, SS5 1,870 s.
  - 18 units: 2^1.5 times the nine-unit strip; 36 units: 8 times.
  - A1: the level-soil loam F1 strip (129 s), a proxy.
  - A2: SS5 times the chain's F2-to-F1 cost ratio (3.65), padded; a proxy. By the 1.5 power on the cell count it would
    be about 15,000 s, which is why A2's cap is 21,600 s.
  - Half-step runs taken as twice the registered-step run, and open-end, control and lowered-table runs as equal to the
    closed strip: assumptions, not measured.
- SS1, SS2, SS4 and SS5 are the archived strips of the sloped test (fa1e52a). SS2 and SS5 are comparators for gates K2
  and K3; they may be used only if K1 (a) reproduces them through the built code.
- Refitted projections. With w the process wall of a completed run: for loam, the 36-unit runs' projections become
  w(B1)² / w(SS2) at 10 % (B3, C3) and w(SS1)·(w(B1) / w(SS2))² at 2 % (B5); for clay the same with B2, SS5 and SS4. The
  2 % runs borrow the 10 % growth; no 18-unit run exists at 2 %. If C1 or C2 completed, C3's and C4's projections are
  multiplied by w(C1) / w(SS2) and w(C2) / w(SS5).
- If B1 (or B2) does not complete, its wall is no measure: that soil's 36-unit runs are not launched (§7).

## 4. Observables and the comparison contract

- Per run with features and per unit, at the registered reading times: F, C + I, the surface water passed on, gross X
  out. Per unit over the whole event: S_f max, ψ_b max, t95, each as `strip9.py` computes it at fa1e52a (the record
  states which include the start state). For the end (the outlet at x = N m): the outflow at every reading time, the
  peak, t10, t50, t90.
- Marks as 68de303 §3: 2 % or 0.5 L/m for volumes, 0.005 d for times, 0.005 m for heads, 5 % for the peak, with the
  outlet's exemption under 0.5 L/m and the rules for t95 "not reached" on one or both sides as in 48e5bd2 §3.
- For a compared pair, a the run under test and b the comparator: e = |a − b| / mark(b). The comparator is: SS2 and A2
  (the F2 runs) in K2, in both soils; SS2 and SS5 in K3; the closed run in part C. Outlet crossings (t10, t50, t90) are
  taken against the comparator's final outflow in a compared pair, and against the run's own final outflow where there
  is no comparator (part B, and the site totals of C, D, E).
- Every run must hold every required reading for every one of its N units and for the end: the expected array sizes, all
  values finite, and no null other than t95's "not reached". The reader checks all N units; it has no nine-unit loop.

Site totals, for every run, in L per metre of width and as shares of the rain: the outflow at the outlet Q; the change of
subsurface water ΔW (soil, fill and specific storage, as the strip's `stor`); the change of surface water; with the open
end, B_out, B_in and B. For runs with features also the sums over units of F and of C + I; these are exchange totals,
not parts of the rain, and are not shown as a partition.

Reported for every run, not gated: per plane, the net and gross subsurface flow by the event's end; per unit, the change
of subsurface water; process wall, cells, accepted steps, the distribution of step sizes (the share of steps and of event
time over 0.00125 d), failed attempts by reason, fallback uses on accepted steps and over all attempts, the smallest step
after a failed attempt, the iteration counter over all attempts and over accepted steps; the process's peak resident
memory if the driver can read it. For part B: per soil, log2 of the wall ratio from 9 to 18 and from 18 to 36 units.

Saved by every run, permanently: the settings (anchor, table height, open end, features, largest step), the start state,
every phase-end state, the step table, the series, and with the open end the per-step B_out and B_in.

## 5. Gates and outcomes

| Gate | Applies to | Rule |
|---|---|---|
| K0 validity | every completed strip run | the strip balances of 68de303's J0, each within its registered relative tolerance: the whole domain, P − Q − B − ΔW − Δ(surface water) = 0 with B = 0 for a closed end; every fill (a control has none); every one-metre unit region with the subsurface flows through both of its planes, the last region also losing B. Denominators as inherited; the last region's gross inflow includes B_in. For constructed runs with no rain (K1 d, e, g) the tolerance is absolute: 1e-3 L/m for each one-metre region and fill, and N × 1e-3 L/m for the domain. This value is chosen here, before any run of this package, from what the supplements showed of the stop at 1e-8 (errors up to 2.3e-4 L/m). V1–V7 keep their own criteria. A capped or stalled run has no K0 reading |
| K1 verification | before any other run | Items (a)–(h) below. Each must pass |
| K2 mesh screen | A1 against SS2; SS5 against A2 | every gated reading of every unit and of the end, of the working-mesh run against the other level, has e ≤ 1, with the F2 run as b in both soils. A two-level screen: it cannot show a trend |
| K3 largest-step screen | A3 against SS2; A4 against SS5 | every gated reading has e ≤ 0.25, the registered-step run as b. The launch path sets and saves the largest step 0.00125 d; a run whose saved setting is not 0.00125 d fails K3 |
| K4 completion | every run of A–E | completes under its cap; no step under 1e-7 d after a failed attempt |
| K5 readings | every run of A–E | the run holds every required reading (§4) |

K1's items. Meshes, durations, samples and any tolerance not given here are fixed in §9 before any of these runs. Each
verification run is capped at 1,800 s, except the two full regressions of (a), capped at 3,600 s each.

- (a) Regression through the built code at the defaults (anchor as today, table 0.35 m, open end off, features on):
  the archived strips SS2 and SS5 in full, the archived strip S1 (loam, long, F1, S = 0) and the archived three-unit rest
  strips of 68de303 are reproduced identically by the comparison contract of 68de303 §9.3 (a). A unit test compares the
  built `model.py` with fa1e52a's, loaded from git, with the open end off: residual, Jacobian, flows and projection, bit
  for bit, on the tiny and F0 meshes at S = 0, 0.02 and 0.10, with and without features.
- (b) The suite and V1–V7 pass.
- (c) Anchor: for N = 18 and N = 36, at S = 0.02 and 0.10, the start's cells and surface stores over the last nine
  units equal the nine-unit strip's start to 1e-12 m; and the start's potential, computed by the checker from
  coordinates, is constant over the whole strip to 1e-12 m.
- (d) Rest, closed: an 18-unit strip at S = 0.10, each soil, no rain, 0.9 d: the largest change of p over every accepted
  step (a saved diagnostic, not phase ends alone) at most 1e-6 m; K0's absolute balances.
- (e) Rest, open end: the same with the open end on; in addition B_out and B_in each stay under K0's absolute tolerance
  for the last region.
- (f) Open end by hand. On constructed states of an unsaturated and partly saturated last column, with the cell pressures
  set so that some rows have ΔH > 0 and others ΔH < 0 at once, and kr(p_i) ≠ kr(p_b): each face's flow equals the hand
  value of §2.3 to rounding, with its sign; the residual's sign and the meters' B_out and B_in (kept apart per face)
  agree with the hand sums. The hand value is computed by the checker from §2.3's formula with the soil's curves, not by
  calling the model's flow routine. A second hand value with the upstream rule in the place of the arithmetic mean must
  differ from the model's flow by more than 1 %, so that the test can tell the two rules apart. The half-cell distance
  and the S·h term are each tested by a case in which leaving it out changes the hand value by more than 1 %. The
  Jacobian with the open end on agrees with finite differences.
- (g) Drain-down, open end: a three-unit strip at S = 0.10, no rain, started from a level table whose potential is
  0.30 m above H_N, the outside state left at H_N (fixed independently of the start): the instantaneous net flow through
  the open end is outward at every accepted step, the cumulative B is over 1 L/m by the end, and K0's absolute balances
  hold with B in them.
- (h) Control: with `channels=False` no cell has the fill's material (a test on the mesh's material array), and a
  three-unit control strip at rest stays at rest as in (d).

If K1 fails or cannot be finished within its budget, the package's outcome is **Verification failed**; no other run
starts and no part has a result.

**Outcome per soil for parts A and B, first row that applies.** The gates that count are K1 and, for that soil's runs of
parts A and B only, K0, K2, K3, K4 and K5. A failure in parts C, D or E does not change it.

| Outcome | Condition |
|---|---|
| Incomplete | any of the soil's runs of part A or B is missing, capped, stalled, or fails K0, K4 or K5. The record names each such run and how it ended |
| Mesh or step dependence not excluded | K2 or K3 fails |
| Qualified for the first version | every gate that counts passes |

Whatever the outcome word, the record reports every gate that could be evaluated, with every reading over 1 mark in K2
and over 0.25 marks in K3.

What "Qualified for the first version" means, and no more: for that soil, the long storm, this start recipe and this
geometry, the strip completes with its balances and readings at 9 and 18 units at 10 % and at 36 units at 2 % and 10 %,
each 36-unit run within 8 hours; and at nine units and 10 % its gated readings are within the marks across one mesh level
and within a quarter of the marks when the largest step is halved. It is not a statement about other storms, other
lengths, other starts or other slopes.

**Parts C, D and E have no outcome word.** A comparison is made only if both of its runs completed and passed K0, K4 and
K5; otherwise the record says which run was missing or invalid and gives no number for that comparison. A missing value
is never read as a difference.

- Part C, per soil and length (9 and 36 units): e for every gated reading of every unit and of the end, open against
  closed; the **reach**, the number of units counted from the downslope end up to and including the most upslope unit
  that has any gated reading with e over 1 (zero if none; the end's readings are reported apart); the site totals of both
  runs; B_out, B_in and B.
- Part D, per soil and slope: the site totals of the strip with features and of the control side by side, and their
  differences in L/m and as shares of the rain; the outlet's peak, t10, t50 and t90 of both; per unit, the change of
  subsurface water of both.
- Part E, per soil: the same site totals for the lowered table (E1, E2 against SS2, SS5), and the features' effect at the
  lowered table (E1 − E3, E2 − E4) beside the effect at the registered table (SS2 − D1, SS5 − D2).

## 6. What this package cannot show

- No 36-unit run has a mesh or step comparator. At 36 units, completion, the balances and the readings' presence are the
  only checks; part C's pairs compare two runs of the same code.
- K2 is at nine units, 10 % and the long storm, across one mesh level. The loam screen compares F2 with the coarser F1,
  not with a finer mesh.
- K3 halves the largest step only. In SS5, 21 of 3,515 accepted steps are over 0.00125 d, covering 4 % of the event; the
  rest are already smaller, set by the solver's convergence. K3 is therefore a screen of the largest steps, weak for
  clay. It does not exclude time-step dependence, and it does not test the stopping tolerance.
- K4's floor on steps after a failure is a completion safeguard, largely enforced by the solver's own stall rule. It is
  no accuracy test.
- Nothing is checked against another code. The slope term, the open end and the control are verified by constructed
  checks only.
- The start is a level table at rest; the upslope soil of a long strip starts unsaturated, and the start's wetness
  depends on the slope and the length. A unit of one length is not comparable with the same unit of another length. A
  table that follows the ground, with flow before the storm, is not tested. Part E moves the table once, at nine units.
- The open end is one idealisation. The reach is measured against the marks for one storm.
- Part D's difference is the effect of the fills in this model, for one geometry, one storm and one start. It rests on
  totals of a code whose split of the intake is not established, and on no field data.
- 2-D; one spacing and one fill geometry; one rain rate; the long storm; slopes of 2 % and 10 %; lengths of 9, 18 and
  36 m, not every length between.
- The surface convention of 68de303 §2.1 (a small-slope approximation) and the ψ_b proxy stay.
- It repairs no earlier registered outcome.

## 7. Stop rules

1. No tracked file is edited or committed while a run is going.
2. Gates, marks, readings, the run table, the caps, the order and the outcome table are frozen at this commit. §9 may add
   detail and may not relax them. The implementation is frozen at the commit of the accepted §9 (§2.5). A later change
   to the solution ends the package: results before it stand, and nothing run after it replaces a registered outcome.
3. The reader and gate code is committed and accepted by the reviewer before the first run of parts A–E. The reviewer
   checks each registered threshold against the line of code that applies it. A later correction to tooling (driver, cap
   enforcement, readers, tables) is allowed between runs, committed alone and accepted before it is used; a corrected
   reader may only implement this page as written, the committed form is kept, both forms are run, both classifications
   are reported, and the reviewer states which follows this page.
4. Before each launch the builder states the run's current projection (the table's, or the refitted one of §3). The
   launch goes ahead only if all three hold: the projection is at most 1.5 times the table's value; the projection is
   under the run's cap; the budget used plus the run's cap is within the budget (§8). If any fails, the builder stops
   that run and the reviewer asks Arik. Arik's approval of the run table covers only launches that meet all three.
5. If K0 fails in a completed run, or K1 fails, the package stops and the reviewer reports to Arik.
6. A run that needs another run is not launched if the other is missing, capped, stalled or fails K0, K4 or K5:
   - B3, B5 and C3 need B1 complete; B4, B6 and C4 need B2 complete;
   - C3 needs B3 valid; C4 needs B4 valid;
   - E3 needs E1 valid; E4 needs E2 valid.
   Such a run is then missing, and the record says why. Runs that do not need the failed run proceed, subject to rule 4.
7. A failure of K2 or K3 stops no run.
8. At most one diagnosis round, named by the reviewer before it runs, within the budget; it changes no outcome.
9. Runs before §9 is accepted, and whole registered runs as smoke, are forbidden.

## 8. Budget and conduct

- Runs of parts A–E: 144,000 s of summed process wall (40 h), which also pays for capped runs and the diagnosis round.
  Verification: 14,400 s. The caps sum to more than the budget: completion of every run is not guaranteed by it, and a
  capped long run can leave too little for the last ones (rule 4 then applies).
- The reviewer reads `model.py`'s diff line by line before accepting §9, and recomputes, from the raw series and
  independently of the reader, K2 for one soil, the reach for one run and part D's differences for one pair.
- Codex reads this registration before its commit and the record before its acceptance.
- Record: `validation/sanity/strip_tool_qualification__<date>.md`, the registered outcomes first, then parts C, D and E;
  a STATUS §5 paragraph worded by the reviewer.

## 9. Build addendum

Written by the builder (pids-03) on 2026-12-24 after d4df945 (draft 1). Accepted by the reviewer (pids-5d) on
2026-12-24, with three additions (9.3), which are in the build. The reviewer's rulings are written in below as the
reviewer's. The build and this section are committed together, alone. That commit freezes the implementation (§2.5).
No run of any kind came before it; the only strips that ran are the small F0 cases of the test suite.

### 9.1 The code

Changed files, against fa1e52a (the sloped test's frozen implementation):

- `model.py` (+37 −2 lines). It changes only for the open end of §2.3.
  - New input `open_end_H`, the outside potential H. The default is None, and then the end is closed. The open end
    exists only in the mode "inhouse" (another mode with `open_end_H` given is a ValueError: the reviewer's addition a).
  - In `__init__`, with the end open: the cells of the last column, base to top; h = Δx/2 of that column;
    K_i·Δz_i/h; p_b = H − z_i·c + x_N·S, with x_N the face's x (N m); kr(p_b) with each cell's own material. If a fill
    touches the face, the model is not built (a ValueError).
  - In `residual`: ΔH = p_i − p_b + S·h; Q_i = (K_i·Δz_i/h)·½(kr(p_i) + kr(p_b))·ΔH; R_i gains +Δt·Q_i; the Jacobian's
    diagonal gains Δt·(K_i·Δz_i/h)·(½(kr(p_i) + kr(p_b)) + ½·kr′(p_i)·ΔH); `last_fluxes()["B"]` holds Q (outward
    positive). The key "B" exists only when the end is open. The sign is that of the interior faces (R[a] += Δt·F, F
    out of a).
  - With H = H_N and x_N = N: p_b = Φ0 − z_i·c + 9·S, the formula of §2.3.
- `case.py` (+3 −2): `initial_state(model, x0, z_table=Z_WT)`, with Φ0 = z_table·c − 4.5·S. The default is today's start.
- `strip9.py`:
  - inputs `anchor` ("today": x0 = 0; "last_nine": x0 = 9 − N), `z_table`, `open_end` (H = the start's own potential,
    H_N with the anchor last_nine), `open_end_H` (H given apart from the start: K1 (g)), `features` (False: the control,
    `Model(channels=False)`); the command line gains `--anchor`, `--z-table`, `--open-end`, `--open-end-H`,
    `--no-features`, `--dt-max`; the settings save all of them and the solver's settings with dt_max;
  - `start.npz` holds the start;
  - the meters: per face and accepted step, the outward and the inward volume of the open end apart (B_out, B_in); B
    leaves the domain and the last region; B_in joins the last region's gross inflow; per step the largest change of
    any unknown over the step (`dp_step_max`) and since the start (`dp_start_max`); the series holds B_out, B_in,
    B_out_step, B_in_step;
  - the summary gains the site totals of §4 (`site`) and B_out_L, B_in_L. The readings gain B_out and B_in only when the
    end is open, so that a closed run's readings stay as fa1e52a's (68de303 §9.3 (a) compares the readings whole);
  - a control's units carry no fill readings (`units = [{}, ...]`).
- `capped_any.py` (+3): the run's peak resident memory, `getrusage(RUSAGE_CHILDREN).ru_maxrss` after the wait (bytes on
  macOS), in the cap record. A capped run is killed and then waited for, so its peak is counted too.

Unchanged: `solver.py`, `meters.py`, `readrule.py` and `curves.py` are byte-identical to fa1e52a.

New files:

| File | What |
|---|---|
| `strip_runs.py` | the driver: K1's runs (step `verify`), the 22 runs of §3 (step `runs`), caps, budgets, rules 4, 5, 6, the ledger |
| `verify_strip/strip_k1.py` | K1's constructed runs (d), (e), (g), (h) through `strip9.run` |
| `verify_strip/k1_check.py` | K1's checker: one JSON with every item and `K1_passes` |
| `reading_strip/strip_gates.py` | K0, K4, K5 and a run's validity (rule 6) |
| `reading_strip/read_strip.py` | the reader: K2, K3, the outcome per soil, parts B to E, the reported values |

Tests, written before the code they test: `test_strip_open_end.py` (20), `test_strip_tool_build.py` (27),
`test_strip_gates.py` (16), `test_strip_runs.py` (36), `test_strip_k1.py` (6), `test_strip_k1_check.py` (15),
`test_read_strip.py` (28); `test_capped_any.py` gains one, and `test_slope_runs.py`'s spies take the new `z_table`. The
suite has 510 tests, and all pass. One exception to the order: in `strip_k1.py` the tests and the code were written in
the same step, and the tests were not run before the code.

What the tests establish, in short:

- K1 (a)'s unit test: the built `model.py` against fa1e52a's, loaded from git, with the end closed: residual, Jacobian,
  flows and projection bit for bit, on the tiny and F0 meshes, at S = 0, 0.02 and 0.10, with and without features.
- In small: fa1e52a's `strip9.run` against the built one at the defaults (F0, three units, S = 0 and 0.10), identical by
  `compare.identity`. The first form of the build failed this test on the readings (B_out and B_in in every reading).
  The readings of a closed end now stay as before.
- The start at the defaults is fa1e52a's bit for bit. K1 (c) for N = 18 and 36, S = 0.02 and 0.10, F0 and F1, and at
  loam's F2 for N = 36 (399,168 cells), at both slopes.
- §2.3 by hand (the soil's curves, not the model's routine), with both signs at once and unsaturated and saturated
  rows; the upstream rule, a whole cell and no S·h each differ from the model by more than 1 %; the residual's change is
  Δt·Q on the last column only; the Jacobian against finite differences, loam and clay; the open end refused outside the
  mode "inhouse".
- The meters' B_out and B_in per face; the last region and the domain with B; a short open run's balances; the site
  totals close (rain − Q − B − ΔW − Δsurface within the domain's worst imbalance).

### 9.2 Choices this page left open, and the reviewer's rulings

The builder proposed each item below. The reviewer accepted points 1 to 18 as proposed, with the notes marked
"Reviewer".

1. **Anchor.** All 22 runs use the anchor last_nine. For N = 9 this is x0 = 0, today's start.
2. **The open end in C1 to C4.** The outside potential is the start's own, H_N (`--open-end`). K1 (e) checks that it is
   H_N to 1e-12 m, from §2.2's formula in the checker.
3. **K0 in a control.** The meters of a control still count the infiltration over the fill's footprint columns as "C"
   and have no fill storage or fill faces. Their "fill" line is then C itself (2.5 L/m per unit after 0.02 d of rain in
   a test). Reviewer: confirmed. In a control K0 reads the domain and every region; the fill line is reported and not
   read. A control's C, I and X are not read anywhere.
4. **K0's absolute form** applies when the run's rain is exactly zero (K1 (d), (e), (g), (h)): 1e-3 L/m per region and
   fill, N × 1e-3 L/m for the domain. Otherwise the relative form of 68de303's J0 (`compare.h0_strip`'s rule), with B.
5. **K4**: the run's outcome is "completed"; it is not capped; its exit code is 0; its process wall is under its cap; no
   step under 1e-7 d after a failed attempt.
6. **K5**, for every phase end: every reading array has N values (planes N + 1), all finite; with features, per unit F,
   C + I, the water passed on and gross X out at both reading times, S_f max and ψ_b max finite, t95 present (null only
   as "not reached"); the end's outflow at both reading times, its peak, t10, t50 and t90 against its own final outflow
   (not required when the final is under 0.5 L/m, as chain_gates); the site totals and the per-unit change of subsurface
   water finite; the series arrays present with one row per accepted step. With the open end, B_out and B_in in every
   reading.
7. **The saved data of §4** are checked per run (`read_strip.saved`). Reviewer: a report, not part of K5.
8. **The comparators.** SS2 and SS5 are read from K1 (a)'s reruns through the built code. They are identical to the
   archive in every archived value, and they also carry the site totals. SS1 and SS4 (part D) are read from the sloped
   test's archive; their site totals are computed from their files, with the start rebuilt from fa1e52a's recipe (x0 =
   0, table 0.35 m); K0, K4 and K5 are applied to them as to every run. Reviewer: accepted; the record says so. SS1 and
   SS4 on the condition of addition (b) (9.3).
9. **A K2 or K3 comparison that cannot be made** (a run of the pair missing or invalid). A missing or invalid run of A or
   B already makes the soil Incomplete. If only the comparator is invalid (it cannot be after K1 (a) passes), the soil
   reads "Incomplete", with the reason. Reviewer: accepted.
10. **K3's saved step**: the run under test must be saved with dt_max = 0.00125 d and its comparator with 0.0025 d.
11. **The reach** counts units from the downslope end up to and including the most upslope unit with any gated reading
    over 1 mark. The end's readings are reported apart.
12. **The features' effect** (parts D, E): the site totals of the strip with features minus those of the control: Q,
    ΔW, Δ(surface water), B, in L/m and as shares of the rain.
13. **Part B's log2 wall ratios**: from 9 to 18 units (B1 against SS2, B2 against SS5) and from 18 to 36 units (B3
    against B1, B4 against B2), at 10 %; and at 2 % from 9 to 36 units (B5 against SS1, B6 against SS4). The nine-unit
    walls are the sloped test's ledger's. Reviewer: the 2 % figure is labelled as the ratio over two doublings (9 to 36),
    not as an 18-to-36 exponent (`9_to_36_over_two_doublings_2pct`).
14. **The refits** (§3) take w(SS1) = 621.6 s, w(SS2) = 615.6 s, w(SS4) = 1,765.1 s, w(SS5) = 1,869.9 s from the sloped
    test's ledger (process walls, unrounded), and w(B1), w(B2), w(C1), w(C2) from each run's cap record, if the run
    completed under its cap.
15. **"The change of p" in K1 (d), (e), (h)** is read over every unknown, cells and surface stores.
16. **K1 (g) and (h)** run in both soils (loam F2, clay F1).
17. **Rule 4 stop.** The driver stops before the run and names the failed conditions. Arik's decision is entered by
    name: `--approved CODE` launches it; `--withheld CODE` enters it in the ledger as withheld (missing). Reviewer:
    `--approved CODE` is used only after the reviewer relays Arik's direct approval for that run, never on the
    builder's own reading. Rule 6: a run whose needed run is not valid is entered as "not launched", with the reason,
    and the driver goes on. Rule 5: the driver stops after a completed run that fails K0.
18. **No run of §3 starts** unless K1's JSON says `K1_passes: true`. The reviewer's acceptance of K1 and Arik's approval
    of the run table are conduct; the driver cannot check them.

### 9.3 The reviewer's additions, in the build

- (a) `model.py`: the open end exists only in the mode "inhouse" (its rule is the in-house arithmetic mean). A ValueError
  if `open_end_H` is given with another mode. One test.
- (b) Site totals from files. For the SS2 and SS5 reruns, which have both, K1's JSON reports the largest difference
  between the summary's site totals and those computed from the files with the start rebuilt from the recipe
  (`read_strip._site_from_files(..., rebuild_start=True)`, the path of SS1 and SS4), over Q, ΔW, Δ(surface water), B_out,
  B_in, B, the F and C + I sums and the per-unit ΔW. K1 (a) requires it at most 1e-9 L/m. This is what lets SS1's and
  SS4's file-computed totals stand beside the new runs'.
- (c) K1 (c) also at loam's F2 for N = 36 (the production mesh and length), at S = 0.02 and 0.10. It is in the suite
  (0.02 s per case).

### 9.4 K1's runs

K1 does not start before Arik approves the run table of §3 (the reviewer's ruling, from this page's header). Each job is
a separate process under `capped_any.py`, alone, on mains power, from a clean tree, in this order. Budget: 14,400 s. The
driver checks the budget used plus the job's cap before each one.

| Job | Item | What | Soil, mesh | N | S | Phases | Cap [s] | Expected wall |
|---|---|---|---|---|---|---|---|---|
| V_a_S1 | (a) | S1 at the defaults (long storm, level, sheet 0.02) | loam F1 | 9 | 0 | long storm | 1,800 | 129 s (ledger) |
| V_a_rest_strip3_loam_F2 | (a) | 68de303's rest strip, `slope_verify.py rest --unit strip3` | loam F2 | 3 | 0.10 | 9 × 0.1 d, no rain | 1,800 | 7 s |
| V_a_rest_strip3_clay_F1 | (a) | the same | clay F1 | 3 | 0.10 | the same | 1,800 | 2 s |
| V_d_rest_closed_loam_F2_N18 | (d) | rest, closed | loam F2 | 18 | 0.10 | 9 × 0.1 d, no rain | 1,800 | not known |
| V_d_rest_closed_clay_F1_N18 | (d) | the same | clay F1 | 18 | 0.10 | the same | 1,800 | not known |
| V_e_rest_open_loam_F2_N18 | (e) | rest, open end at H_N | loam F2 | 18 | 0.10 | the same | 1,800 | not known |
| V_e_rest_open_clay_F1_N18 | (e) | the same | clay F1 | 18 | 0.10 | the same | 1,800 | not known |
| V_g_drain_loam_F2_N3 | (g) | drain-down | loam F2 | 3 | 0.10 | the same | 1,800 | not known |
| V_g_drain_clay_F1_N3 | (g) | the same | clay F1 | 3 | 0.10 | the same | 1,800 | not known |
| V_h_control_rest_loam_F2_N3 | (h) | the control at rest | loam F2 | 3 | 0.10 | the same | 1,800 | not known |
| V_h_control_rest_clay_F1_N3 | (h) | the same | clay F1 | 3 | 0.10 | the same | 1,800 | not known |
| V_b_v1_v7 | (b) | `verify/verify_all.sh`: the suite, then V1 to V7 | – | – | – | – | 1,800 | 477 s before; the suite is now 112 s |
| V_a_SS2 | (a) | SS2 in full at the defaults | loam F2 | 9 | 0.10 | long storm | 3,600 | 616 s |
| V_a_SS5 | (a) | SS5 in full at the defaults | clay F1 | 9 | 0.10 | long storm | 3,600 | 1,870 s |

The rest runs (d), (e), (h) and the drain-down (g) use the anchor last_nine, the sheet's slope 0.10 and 0.9 d in nine
phases of 0.1 d (the phases of 68de303's rest runs), so the state is saved at every 0.1 d. The drain-down's table is
0.35 + 0.30/c m above the base at x = N − 4.5 m, so its potential is H_N + 0.30 m. Its outside potential is H_N, given
to the model apart from the start (`open_end_H`). Cells: loam F2 at 18 units 199,584; clay F1 at 18 units 49,896.

K1's tolerances (`verify_strip/k1_check.py`, TOL):

| Item | Passes if |
|---|---|
| (a) | each rerun is identical to its archive by `compare.identity` (every state, step, series array, reading and summary value of the archived run; fields only the new run has are allowed at the top level of the summary and in the series), and passes K0. For SS2 and SS5 also addition (b): site totals from the summary and from the files at most 1e-9 L/m apart. Archives: `unit2d_slope/SS2_strip_loam_long_F2_S0.1`, `unit2d_slope/SS5_strip_clay_long_F1_S0.1`, `unit2d_chain/S1_strip_loam_long_F1`, `unit2d_slope/verify/rest/strip3_{loam_F2, clay_F1}` |
| (b) | `verify_all.sh` exits 0, is not capped, and its log says "verify done". The suite holds (a)'s unit test, (c), (f) and (h)'s material test |
| (d), (h) | the construction as above (checked from the settings); K4; dp_step_max ≤ 1e-6 m at every accepted step; K0 read absolutely |
| (e) | as (d), and the outside potential H_N to 1e-12 m, and B_out < 1e-3 L/m and B_in < 1e-3 L/m |
| (g) | the construction; the saved start's potential from the mesh's coordinates H_N + 0.30 m to 1e-12 m (cells and surface stores); B_out_step − B_in_step > 0 at every accepted step; B = B_out − B_in > 1 L/m at the end; K4; K0 read absolutely, with B |

Measured in the tests on F0 (not K1): a three-unit drain-down passes 2.49 L/m (loam) and 1.50 L/m (clay) in 0.02 d, out
at every step, with domain imbalances of 1.2e-7 and 6.9e-7 L/m.

### 9.5 The saved data (§4), as implemented

Per run folder: `settings.json` (soil, unit mesh, N, cells, mode, eps, slope, sheet slope, anchor, x0, z_table,
open_end_H, features, the solver's settings with dt_max, the phases, kind, the git manifest); `start.npz`;
`state_storm.npz` and `state_rec.npz`; `last_accepted.npz`; `checkpoint.npz` (every 60 s); `steps.csv` (every
attempt: time, step, accepted, iterations, reason, block, landing, norm, the fallback's columns); `series.jsonl` and
`series.npz` (per accepted step: t, dt, the outlet, per unit stor, pond, S_f, ψ_b and the cumulative meters, per plane
the flows, the balances, B_out, B_in, B_out_step, B_in_step, dp_step_max, dp_start_max); `summary.json` (the readings
at every phase end, the units' S_f max, ψ_b max and t95, the site totals, the worst imbalances, the costs). Beside the
folder: `.cap.json` (cap, process wall, capped, exit code, peak memory), `.log`, `.runner.log`. The ledger line of each
run: walls, cap, outcome, the projection stated at launch, peak memory, K0, K4, K5 and validity.

### 9.6 Registered thresholds and the lines that apply them

| Threshold | Line |
|---|---|
| K0 relative 0.1 % | `reading_strip/strip_gates.py:28` (REL), :70–71 |
| K0 absolute 1e-3 L/m, N × 1e-3 | :29 (ABS_REGION_L), :65–68 |
| K0 fill not read in a control | :72, :77 |
| K4 floor 1e-7 d, cap, exit 0 | :30, :92, :94 |
| Marks (2 % or 0.5 L/m, 0.005 m, 0.005 d, 5 %) | `chain_gates.py:21–28` (unchanged) |
| K2 e ≤ 1 | `reading_strip/read_strip.py:154` |
| K3 e ≤ 0.25 and both saved steps | :162–163 (HALF_STEP :47) |
| Reach (e over 1) | :168–170 |
| K1 tolerances | `verify_strip/k1_check.py:42`, :94, :116, :121 |
| Addition (b) | `verify_strip/k1_check.py:146`, :169 |
| The open end only in "inhouse" | `model.py:112` |
| Caps | `strip_runs.py:37–38`, :59 |
| Budgets | :36, :186, :272 |
| Rule 4 (1.5 ×, under the cap, budget) | :184–186 |
| Rule 6 | :55 and `run_valid` / `blocked` |
| Rule 5 | :315 |
| No run before K1 passes | :280 |

### 9.7 Launch plan

1. This commit: the build and §9, alone.
2. After Arik approves the run table (the reviewer relays it): `strip_runs.py verify` (about 4,000 s expected), then
   `verify_strip/k1_check.py`. The builder reports K1 to the reviewer.
3. With K1 accepted by the reviewer: `strip_runs.py runs` in groups, with a report after each: (i) A1 to C2, the twelve
   nine-unit runs (13,710 s by the table); after it, the builder sends the reviewer the result files, and the reviewer
   reports parts D and E to Arik as preliminary; (ii) B1, B2 (7,030 s), with the refitted projections of the 36-unit
   runs; (iii) A4, A2 (11,240 s); (iv) B3, B5, B4, B6; (v) C3, C4. Reviewer: the groups are accepted.

### 9.8 Limits of the build

- Peak memory is read after the run. Nothing limits it during the run. Whether 16 GB holds the 36-unit loam strip
  (399,168 cells) is not known.
- `strip9.py` keeps every step's meters in memory until the end of the run (as at fa1e52a). For 36 units and about
  10,000 steps this is of the order of 0.5 GB. This is an estimate, not a measure.
- `case.manifest` lists `capped.py`, not `capped_any.py`, as the runner (unchanged since the sloped test).
- In a control the meters compute C, I and X over the footprint columns as if a fill existed. They are not read.

## 10. Codex's read of the first text

Codex read the first text before this commit (accept with changes, sixteen points). All are taken:

1. §2.2's consequences were partly wrong ("upslope of the last nine units the table lies below the base" is false at
   2 %) and it claimed that no other start at rest exists. Now the table's height is given by formula and by case, and
   the level is called a chosen start storage.
2. The shifted potential H_N is now told apart from Φ0, for the cells, the surface stores and the open end's outside
   state; the slope's effect on the toe's table is stated.
3. The open end is now an explicit equation (arithmetic mean of kr, half a cell, fixed face pressure, residual and
   Jacobian terms) in the place of "the code's face rule".
4. K1's open-end checks could not tell a right boundary from a wrong one. (f) now needs unsaturated rows, both signs at
   once, a hand value independent of the model's routine, and cases that separate the kr rule, the half cell and the
   gravity term; (g) fixes the outside level independently and asks for instantaneous outward flow.
5. K0 now states the domain identity with B, gross flows kept apart per face and step, the denominators, and the
   absolute tolerance per region and for the domain; it says that 1e-3 L/m is a new choice.
6. The archived comparators SS2 and SS5 are now reproduced in full in K1 (a), with their own cap; the anchor check
   covers N = 36, both slopes and the surface stores.
7. The comparison contract is explicit: e = |a − b| / mark(b), the comparator per gate, the inherited t95 and outlet
   rules, own-final crossings where no comparator exists; K3's failures are reported from 0.25 marks.
8. Missing data now has a route: K5 for every run, and no comparison of parts C–E without two valid runs.
9. K3 is named a largest-step screen and its weakness in clay is stated with SS5's step counts; the launch path must set
   and save the halved step.
10. A saved-data contract is added; "soil water" is defined as the strip's subsurface storage; F and C + I are not
    shown as a partition; iteration counters are over all attempts and over accepted steps.
11. The projections' bases are named, with A1 and A2 as proxies; A2's cap is raised to 21,600 s.
12. The refit rule is explicit, including the 2 % runs and an incomplete 18-unit run.
13. The budget is raised to 40 h and its interplay with the caps is stated; the 8 h is named a target of this package.
14. Launch conditions, dependencies between runs, the scope of "every gate that counts" and the reporting of gates
    under "Incomplete" are stated.
15. Scope contradictions are removed (18 units at 10 % only; "no mesh or step comparator" at 36 units), "Qualified" is
    confined, and the parent's rule for corrected readers is restored.
16. Parts D and E are added on Codex's advice: a control without features, and one lowered start table, because every
    run before had the same fills and the same hidden start.
