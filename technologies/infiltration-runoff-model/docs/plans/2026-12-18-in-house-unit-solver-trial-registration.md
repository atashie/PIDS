# Registration: an in-house solver for one unit, a bounded trial (2026-12-18)

**Decision:** Arik, 2026-12-18: "Proceed as recommended", on the reviewer's recommendation after the single-unit mesh
and stall record (`validation/sanity/unitmesh_test__2026-12-18.md`, 5147809; "the record" below).
**Written by** the reviewer. **Built and run by** the executing session. The reviewer gates: the build addendum (§9)
before any read run, and the record.
**Scope:** one closed, level, 2-D unit, the record's unit. No field model, no network, no change to any existing file,
no ParFlow source change.

## 1. Question

The record shows what ParFlow costs as the unit's reference:

- In loam with run-on, the channel intake and the exchange come inside 2 % only at cells of 7.8 mm, and the soil
  infiltration not even there. Without run-on, and with no channel, the outflow is still moving at the finest level.
- A loam unit at that cell size took 6.2 min (fed) and 51 min (unfed).
- In clay the accepted setting (K2) stalls on the fine fed meshes.
- The surface acts at the top cell's centre; the largest base head is close to D − dz/2 on every level.

**Can a small in-house solver give this unit's answers, mesh-converged inside the record's marks by its own evidence,
in clay as well as loam, consistent with ParFlow where ParFlow established a value, at about a minute per unit and
storm?**

The gates of §4 answer it. They are fixed here. The trial does not ask whether the unit's equations are the right
physics (§5).

## 2. Constructions

### 2.1 The problem (the record's; fixed)

- **Unit:** x ∈ [0, 1] m down the slope, z ∈ [0, 3] m upward from the base, 1 m along the channel (volumes per metre,
  reported in L/m). The fill is the rectangle x ∈ [0.375, 0.625], z ∈ [2.6875, 3.0], flush with the surface.
  **UNIT-0:** no fill.
- **Subsurface:** Richards' equation with isotropic conductivity. The layers are level: the routing slope does not tilt
  the subsurface. Sides and base closed. At the fill's walls and base: continuous pressure and normal flux, no added
  resistance.
- **Storage** per volume: φS + Ss S p, with S the total saturation (residual included), φ = θs, Ss = 1e-6 1/m. The
  whole product S p is differenced in time (ParFlow's form, `nl_function_eval.c` 471).
- **Curves:** van Genuchten–Mualem (θr, θs, α 1/m, n, Ks m/d): clay (0.098, 0.459, 1.50, 1.25, 0.148), loam (0.078,
  0.43, 3.6, 1.56, 0.25), fill (0.045, 0.43, 14.5, 2.68, 864).
- **Surface:** per unit width, ∂h/∂t + ∂q/∂x = r − e, with h = max(p_s, 0), p_s the pressure head at the soil surface,
  q = √0.02 / n_M · h^(5/3) toward +x, n_M = 0.05 s m^-1/3, r the rain, e the flux into the ground at the surface.
  Where the surface is dry, h = 0 and e = r.
- **Edges of the surface:** at x = 1 the sheet's own q leaves (kinematic outlet). At x = 0, q = 0 (unfed) or q = Q_in
  (fed). The run-on is a boundary term of the surface balance. It is not put into the ground and it is not a head.
  ParFlow's extra top flux Q_in / dx on the first cell is the same term for that cell.
- **Start:** hydrostatic, p = 0.35 − z.
- **Forcing:** r = 0.5 m/d in rain. Long storm: 0.6 d rain, 0.3 d dry. Two-storm: 0.30 d rain, 0.20 d dry, 0.30 d rain,
  0.30 d dry. Fed: Q_in = 0.25 m³/d per m during rain. Unfed: Q_in = 0.

### 2.2 The solver (requirements; the choices are the builder's, written in §9 before any read run)

1. **Location:** new code in `prototype/unit2d/`, with its own tests. It may read existing code; it edits none.
   Python with NumPy and SciPy from the repository's environment; nothing new is installed. One thread
   (`OMP_NUM_THREADS`, `OPENBLAS_NUM_THREADS`, `VECLIB_MAXIMUM_THREADS` = 1).
2. **Mesh:** cell-centred finite volumes on a tensor mesh whose spacings vary in x and in z. Every level has mesh lines
   on the multiples of 0.0625 m in x, on x = 0.5 m and on z = 2.6875 m, so the record's bins, regions and meters exist
   exactly. §9 gives the face transmissibilities on unequal cells and at the fill's faces and corners.
3. **Surface at the face:** p_s acts at the top face of the top cells. §9 gives the form (a surface unknown per
   column, or a node on the face), the exchange e with its half-cell gravity term and its sign, and the dry-surface
   treatment.
4. **Saturation and switches.** The clay curve (n = 1.25) has almost no storage capacity just above p = 0 and an
   unbounded dkr/dp as p → 0 from below. The arm B prototype's clay stall was diagnosed on top cells at p = 0, and partly
   on its own line search (`validation/sanity/armB_D5__2026-12-15.md` §4). ParFlow's clay stalls are line-search
   failures while cells cross saturation (the record §3, a description and not a cause). §9 therefore contains:
   - the formulation chosen for this, and why;
   - an inventory of every switch in the residual (saturation, a pond appearing and vanishing, the upwind direction,
     the joins of any regularisation), each with a test that steps the state across it and checks the residual and the
     Jacobian on both sides;
   - the residual's scaling, and a stop and a line search that use the same norm;
   - an immediate, named error on any non-finite state, residual or Jacobian.
5. **Regularisation, if any:** any departure from the exact curves (a table, a smoothing near saturation, an air-entry
   value) is declared with its width ε and is on in every run, loam included. It is subject to gate G4.
6. **One setting:** one set of solver settings for every read run, both soils, every level. No per-case tuning.
7. **Time:** backward Euler or a declared alternative. §9 fixes the largest step and the step rule. Reading times are
   step ends. A step shortened to land on a reading or forcing time is logged as a landing step.
8. **Linear solves:** direct (sparse LU).
9. **Meters** from the residual's own face fluxes, with the record's definitions (`parflow/cases/unitcell_read.py`,
   `unitmesh.py`; registration 4d34358 §3, §9.6, §9.7):
   - C: the exchange e over the channel's top. I: over the 0.75 m of soil surface. **For UNIT-0, I is over the same
     0.75 m, and the channel's position (0.25 m) is listed apart**, as the record does.
   - X between fill and soil: outward and inward parts taken face by face and step by step before any sum; walls and
     base apart; net.
   - Q at x = 1; the pond; the run-on volume.
   - S_f = Σ θ V over the fill (pore water; the Ss part apart). t95 = the time S_f first reaches 28.57 L/m, by the record's linear
     interpolation between step ends (`unitmesh_marks.py`), or "not reached".
   - ψ_b: the mean pressure head of the two cells that touch x = 0.5 m in the fill's lowest layer, plus half that
     layer's thickness (the record's reader). On any mesh this is a value at the centre of the base.
   - The 16 bins of 0.0625 m, the first 0.0625 m, the four regions' storage.
   - Balances as the largest cumulative imbalance over the run: the whole unit, and the fill as a region.
   - Series at every step: Q, the pond, C, I, X, S_f, ψ_b.
10. **ParFlow-like mode:** the same code on a uniform mesh with the surface at the top cell's centre and ParFlow's face
    rules (upstream relative permeability, harmonic Ks, upwinded sheet). It exists for step V3 only.
11. **Each run** writes: its settings; the git head with an empty dirty list; every accepted step and failed attempt
    (time, length, iterations, reason, the block of the largest residual); the series; the state at the reading times;
    a checkpoint of the last accepted state at least every 60 s of wall time; the failed iterate of the last failed
    attempt; the wall time. Runs go to `~/parflow-runs/unit2d/`. A run is capped at 30 min by a kill that is tested
    first.

### 2.3 The mesh families

- **F0, F1, F2, F3:** the builder fixes a base mesh F0 (graded toward the surface, the fill's walls and base, and the
  upslope edge); each next level halves every cell.
- **G0, G1, G2:** a second family with a clearly different grading (§9 says how), each level halving every cell. It
  tests whether the limit depends on the path, which the record could not show for ParFlow.
- F0 and G0 may be tuned in smoke runs. They are fixed in §9 before the first read run.

### 2.4 Steps

**V. Verification (part of the build; no read run starts before V passes; results in §9)**

| Step | What | Passes when |
|---|---|---|
| V1 | Unit tests: the curves and derivatives against ParFlow's formulas; the Jacobian against finite differences on wet, dry and ponded states; the switch tests of §2.2 item 4; the meters' closure | all pass |
| V2 | No rain, 0.9 d, on F0, F2 and G0, both soils | every pressure within 1e-6 m of its start; every face flux under 1e-9 m/d |
| V3 | **ParFlow-like mode against the record's runs**, long storm: loam UNIT fed and unfed at (1, 1), (2, 2), (4, 4); loam UNIT fed at (4, 1); loam UNIT-0 at (1, 1) and (1, 4). C, I, gross X out, net X, C + I, Q at both reading times, S_f max, ψ_b max, t95. ParFlow's values at full precision from `~/parflow-runs/unitmesh/M/m_record.json` | every difference inside 0.5 % or 0.1 L/m (heads 0.001 m, times 0.001 d) |
| V4 | The sheet alone on a sealed surface, rain 0.5 m/d, on F0's and F2's x spacing: the outflow series against the kinematic wave's analytic hydrograph | at ten times spread over the rise, within 2 % of the steady outflow; the steady outflow within 0.1 % |
| V5 | Steady vertical flow at a fixed downward flux in a loam column and in a clay column above a water table, graded z: the pressure profile against an independent quadrature of dψ/dz = q/K(ψ) − 1 | within 0.001 m at every cell on the finer of two meshes; the error falls between them |
| V6 | Steady saturated flow through fill and loam in series and side by side | the flux within 1e-6 of the analytic value |
| V7 | The cap kills a run that will not finish; nothing is left running | shown |

- V3 in clay (UNIT unfed at (1, 1) and (2, 2), against the record's K2 runs) is run and reported. It is not a condition:
  the ParFlow-like mode may stall there as ParFlow does.
- If V3 cannot be made to pass, the builder reports to the reviewer before going on.
- V3 shows that the code's equations, forcing and meters are ParFlow's when it is given ParFlow's discretization. It
  does not show that the in-house mode (face coupling, grading, face rules) converges to the same limit. G1, G1b, G2,
  V5 and V6 bear on that.

**R. ParFlow, bare soil further (information; ParFlow 3.15.0 unchanged, the record's deck and reader)**

The record's UNIT-0 depth series is still moving at (1, 8). Loam UNIT-0 long unfed at (1, 16), (1, 32) and (2, 8);
(2, 16) and (1, 64) only if (1, 32) took under 5 min. K2; where K2 stalls, B1 (the record's §9.14 rule). One at a time,
each capped at 20 min, part R at 1.5 h. Read by the record's §4 rule and reported beside N3. It gates nothing.

**N. The read runs (in-house mode, the one setting of §9), in this order**

| Row | Case | Levels |
|---|---|---|
| N1 | loam UNIT long fed | F0–F3, G0–G2 |
| N2 | loam UNIT long unfed | F0–F3, G0–G2 |
| N3 | loam UNIT-0 long unfed | F0–F3 |
| N5 | clay UNIT long fed | F0–F3, G0–G2 |
| N6 | clay UNIT long unfed | F0–F3, G0–G2 |
| N7 | clay UNIT-0 long unfed | F0–F3 |
| N4, N8 | loam and clay UNIT two-storm fed | F1–F3 |
| N9 | Floor: each of N1, N2, N3, N5, N6, N7 at W, and N1 and N5 at F3, at half the largest step and at a ten times tighter stop | |
| N10 | Regularisation, if any: N1, N2, N5 and N6 at W with ε/2 and ε/4; N1 and N5 also at the level after W, if there is one | |
| N11 | Cost: N1–N8 at W, each alone on the machine, on mains power. Wall time from process start to exit, output included. Three times and the median; once if the first takes over 300 s | |

**The working mesh.**

- A level **qualifies** for a quantity if the quantity is settled there, or settled at a coarser level, or inside the
  mark by estimate there or at a coarser level. (The record's "settled at L" needs two finer levels, so it can name F0 or
  F1 only; F2 and F3 qualify through a coarser level or through the estimate.)
- W_loam is the coarsest F level that qualifies for every G1 quantity of N1, N2 and N3. W_clay is the same for N5, N6
  and N7. **W is the finer of the two**, and it is the mesh the outcome adopts for both soils. If clay has no such level,
  W = W_loam and clay fails G1. If loam has none, G1 fails for loam; N9 to N11 then run at F2 for the record.
- The levels are named from the runs by §4's rule. Then N9 runs at W. A quantity whose floor at W is not under a quarter
  of its mark gets no spatial statement and fails G1. W is not moved to rescue it.
- **Order and reserve:** the rows run in the table's order. Of the read runs' budget (§7), 2.5 h are kept for N9 to
  N11; N1 to N8 stop at 5.5 h.

## 3. Observables

Those of §2.2 item 9, at the end of each rain period and of the event, with the record's names. Per run: steps, failed
attempts by reason, the smallest step that followed a failed attempt, the balances, the run-on gap, the wall time and
its shares in assembly and in the linear solves. For the fed and unfed long storms at W: the hydrograph, the pond's
history, and whether any state left its admissible range.

## 4. Gates and decision rules (fixed now; not changed after a read run)

**The reading rule** is the record's (registration 4d34358 §4; `parflow/cases/unitmesh_marks.py`), applied to F0–F3 as
it was to (1, 1)–(8, 8): "settled at L", "inside the mark by estimate at L", "not established". The mark is 2 % of the
value on the finest completed level or 0.5 L/m; heads 0.005 m; times 0.005 d. One addition: differences between levels
that are all under 1 % of the mark count as equal, and the "not growing" condition is then met.

| Gate | Reading | Passes when |
|---|---|---|
| G0 validity | Every read run: the unit's and the fill's largest cumulative imbalance; the run-on volume | within 0.1 % of rain plus run-on; within 0.01 L/m. A run outside is not read, and its row counts as missing |
| G1 self-convergence | N1, N2, N5, N6 on F0–F3: C, I, gross X out, net X, C + I, Q at the storm's end and the event's end; t95; ψ_b max; S_f max. N3, N7: I and Q | W qualifies for each (§2.4), with its floor at W (N9) under a quarter of its mark; and the floors of N1 and N5 at F3 are under a quarter of the mark |
| G1b path | N1, N2, N5, N6: the G family read by the same rule (three levels: a provisional estimate), against the F family | per G1 quantity: G yields a value, which is its provisional estimate where the rule gives one (differences of one sign that shrink), else its value at G2 if G is settled at G0; a G series that gives neither fails. That value is within the mark of F's: F's estimate where the rule gives one, else F's value at W |
| G2 consistency with ParFlow | The in-house limit (the F estimate, or the settled value) against the record's established values, table below | every row within its mark |
| G3 clay completes | N5–N8 on every level, with the one setting | all complete; no step under 1e-7 d after a failed attempt |
| G4 regularisation | N10: each G1 quantity at ε, ε/2, ε/4 | with d1 and d2 the two differences and ρ = |d2 / d1|: either both are under a tenth of the mark below, or ρ ≤ 0.6 and |d1| + |d2| + |d2| ρ / (1 − ρ) (the change from ε to ε = 0 if the differences go on shrinking at the observed rate) is inside 0.5 % or 0.1 L/m (heads 0.001 m, times 0.001 d). The same on the finer level of N10. A stall at ε/2 or ε/4 fails G4 |
| G5 cost | N11's medians | each long-storm case at most 120 s and each two-storm case at most 240 s |

**G2 is a consistency gate between two solvers' limits. It is not an accuracy guarantee:** two values each within a
mark of an unknown truth can differ by more, and ParFlow's uncertainties are extrapolation checks, not error bounds. A
miss therefore reads "unexplained disagreement", not "the in-house solver is wrong".

| Case | Quantity | ParFlow (rounded here; full precision from `m_record.json`) | Mark |
|---|---|---|---|
| loam fed | C at the end | estimate 191.94 | 3.80 |
| loam fed | gross X out at the end | estimate 203.07 | 4.02 |
| loam fed | net X at the end | estimate 186.37 | 3.68 |
| loam fed | C + I at the end | 281.50 at (8, 8), settled but still falling | 5.63 |
| loam fed | Q at the end | 168.50 at (8, 8), settled but still rising | 3.37 |
| loam fed | ψ_b max | estimate 0.3125 m | 0.005 m |
| loam unfed | ψ_b max | estimate 0.3123 m | 0.005 m |
| loam fed and unfed | S_f max | 33.59 | 0.67 |
| loam unfed | I at the end | 140.47 at (8, 8) | 2.81 |
| loam unfed | C + I at the end | 244.24 at (8, 8) | 4.88 |
| loam unfed | gross X out at the end | estimate 150.84 | 3.01 |
| loam unfed | t95 | 0.3060 d | 0.005 d |

**Reported beside ParFlow, reference not established, no gate:**

| Case | Quantity | ParFlow |
|---|---|---|
| loam fed | I at the end | 91.51 at (8, 8), falling; estimate 88.25 ± 0.69 |
| loam fed | t95 | 0.1216 d at (8, 8), falling |
| loam unfed | Q at the end | 55.76 at (8, 8), rising; estimate 57.66 ± 2.33 |
| loam unfed | C; net X at the end | 103.77; 97.87 at (8, 8), falling, no order |
| loam UNIT-0 | I (0.75 m); Q at the end | 122.98; 136.01 at (1, 8), and part R's series |
| clay unfed | C + I; Q at the end | 159.44; 140.56 at (4, 4), three levels, no floor measured |
| clay fed | C; I; C + I; Q at the end | 121.81; 47.76; 169.57; 280.43 at (2, 2), two levels |
| two-storm (N4, N8) | all volumes with their reading; the Q2a gap over the nominal store 30.078 L/m and the Q3a rates, by the record's code (`unitcell_marks.py`) | the record's §4.8: gap 7.2–7.3 %; rates differ 36–43 % |

The record's design-relevant open numbers (the unfed outflow, the fed soil infiltration, bare-soil infiltration) are in
this second table. For them the trial can give an in-house value with its own convergence evidence; it cannot give a
confirmation by ParFlow.

**Outcome: the first row that applies.**

| # | Outcome | When | What follows |
|---|---|---|---|
| 1 | **Not verified** | V does not pass | No read run. Reported. Arik decides |
| 2 | **Incomplete** | The budget (§7) or the revisions (§6) run out with required runs missing, or a required run fails G0 | Reported with what was run. No pass is claimed for the rows that miss |
| 3 | **Fail** | G1 fails for loam (N1, N2 or N3) | The trial ends. Fallbacks: ParFlow with thin top layers and K2, within the record's limits, or another host |
| 4 | **Not confirmed** | G1 passes for loam and G1b, G2 or G4 fails for loam | G1b: the limit depends on the path. G2: an unexplained disagreement, and neither code is called right. G4: the regularisation's effect is not bounded. One diagnosis round, named by the reviewer first. Arik decides |
| 5 | **Loam only** | Loam passes G1, G1b, G2 and G4; G3 fails, or G1, G1b or G4 fails for clay | The solver is the loam unit's reference at W_loam, with its cost stated. Clay remains open. Arik decides |
| 6 | **Accurate, too slow** | G1–G4 pass for both soils; G5 fails | Reported with the cost and its shares. Not the reference for sweeps. Arik decides |
| 7 | **Pass** | G0, G1, G1b, G2, G3, G4 and G5 all pass | The solver is the unit's reference at W. The next step is Arik's |

A gate is read as written. A quantity that misses by a little misses.

## 5. What this trial cannot show

- That Richards' equation and a kinematic sheet are right for a gravel-filled channel 0.25 m wide; cells near 8 mm are
  smaller than the stones. Agreement with ParFlow is agreement between two solvers of one idealisation.
- Anything beyond the closed, level, 2-D unit: no flow along the channel, no subsurface slope, no deeper host, no
  network, one geometry, one rain rate, one start.
- Where ParFlow established nothing, there is no second opinion. The in-house value rests on V, G1 and G1b.
- G1b tests two paths, not all. No floor is measured on the G family or on the levels between W and F3 except N1 and
  N5 at F3.
- The two-storm runs (N4, N8) are gated for completion and cost only. A pass is a statement about the long storm.
- G4's bound assumes the differences go on shrinking at the rate seen over two halvings.
- Cost on one laptop in Python, for this unit. A pass says nothing about a 3-D host.
- A formulation that completes clay here is not shown robust for other soils or drier starts.

## 6. Stop rules

1. V must pass before any N run. Part R may run at any time when no other run is timing (N11).
2. **Revisions.** After the first read run, at most two. A revision is any change that can alter a solution: the
   formulation, a setting, the regularisation, a mesh family, the forcing, the residual or the Jacobian. Each is written
   into §9 and accepted by the reviewer before it runs. The affected verification steps and every read run are then
   repeated. Earlier results are kept and reported. After a second revision that does not pass, the trial ends with the
   outcome it has.
3. A stall, a capped run or a missed gate is a result. A tooling failure (a meter, a reader, a file, with the solution
   unchanged) is fixed, logged in one line, and the affected runs are repeated; it is not a revision.
4. No candidate list is opened on a failure. One formulation, at most two revisions.

## 7. Cost budget (run time is the sum of the runs' wall times, also when they share the machine)

- Build and smoke runs: 3 h of run time.
- Read runs: each capped at 30 min; 8 h for the first pass; 16 h over all revisions.
- Runs other than N11 may share the machine, at most four at once. N11 runs alone.
- Part R: 1.5 h. One ParFlow run at a time, on mains power, with the record's cap.
- No run over an hour. Anything beyond these limits goes to Arik first.

## 8. Conduct

- No tracked file is edited or committed while a run is going. Every read run is on a clean tree.
- Smoke runs are in `~/parflow-runs/unit2d/smoke/` and are not read for any gate.
- **Independent reads:** Codex reads this registration (§10). Before the first read run, Codex reads the solver's code
  read-only, and the reviewer answers its findings. The reviewer recomputes, with separate code, the storage change and
  the balance of at least four read runs from their saved states, and V3's ParFlow values from `m_record.json`.
- The record goes to `validation/sanity/unit2d_trial__<date>.md` and is committed after the reviewer's accept.

## 9. Build addendum (the executing session writes it here; the reviewer accepts it before any read run)

To contain: the formulation and why it answers §2.2 item 4; the switch inventory; the surface form; the face rules; any
regularisation and ε; the nonlinear solver, its scaling, stop and norms; the step rule; F0–F3 and G0–G2 with their
spacings and cell counts; the meters; V1–V7 with their numbers; the smoke runs; the files and tests.

## 10. Independent read (Codex, 2026-12-18, read-only)

Codex read the first draft and refused it with twelve findings, then read the revision and named the rest. All were
taken, as follows.

| Finding | Change |
|---|---|
| The working mesh was circular with the floor check, undefined for a loam-only outcome, and unclear for F2 and F3 | §2.4 "The working mesh": qualification defined; W_loam, W_clay, W; the floor checked at W after it is named |
| ψ_b, UNIT-0's I and t95 were defined differently from the record's reader | §2.2 item 9 uses the reader's definitions; UNIT-0's I is over 0.75 m |
| The continuum problem was underspecified (run-on, surface balance, storage form, fill faces) | §2.1 rewritten |
| V3 was said to show more than it does | Its limits stated under the V table |
| The outcome table was not exhaustive | Seven ordered rows; the first that applies |
| A direction-only gate against ParFlow's unestablished series was unbounded | Removed; those rows are reported with "reference not established" |
| G1b could pass an unconverged crossing; part R could not carry a gate | G1b reads the G family by the rule and fails without a value; clay added; part R is information |
| G2 with "mark + u" mixed consistency and accuracy; four marks were recomputed | G2 is a consistency gate at the record's marks; values from `m_record.json` |
| Coverage: floors, clay UNIT-0, storm-end values; weak V2 and V4; no independent Richards check | N9 widened; N7 and storm-end values in G1; V2 on pressures and fluxes; V4 on the hydrograph; V5, V6 added; G0 on the largest cumulative imbalance, fill included |
| Protection against arm B's failure | §2.2 item 4 (switch inventory and tests, one norm, non-finite errors); checkpoints and failed iterates (item 11); revisions defined widely, budget cumulative |
| G4 did not bound the distance to ε = 0 | Three values, an observed rate, a stated tail; a finer level; its assumption in §5 |
| Cost: 900 s as a pass; budget and timing unclear | 120 s and 240 s; "Accurate, too slow" is its own outcome; one thread; order and a reserve |
| Round-off in "not growing"; landing steps | Differences under 1 % of the mark count as equal; G3 counts steps after a failed attempt |
| Not gated, by choice: the two-storm volumes; floors on G | Stated in §5 |
