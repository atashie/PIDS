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

**Written by the executing session (2026-12-18). Accepted by the reviewer (pids-5d) on 2026-12-18, before any read run:
the first form's formulation, meshes, face rules, regularisation, solver and V results; the fixes after Codex's read of the
code (§9.16 to §9.18); and the reviewer's supplement (§9.19).**

Code: `prototype/unit2d/` (new files only; no existing file edited), committed with this section before any read run:
`curves.py`, `mesh.py`, `model.py`, `solver.py`, `meters.py`, `case.py`, `capped.py`, `readrule.py`, `partR.py`,
`n_runs.py`, `verify/` (V2 to V6, V3's runs and comparison, the bit-identity check, the undershoot diagnostic, the smoke
batches) and `tests/` (158 tests). It
reads, and does not change, `parflow/cases/pf_proc.py` (the cap's kill), `parflow/cases/unitmesh_marks.py` (the record's
rule and t95) and `parflow/cases/unitmesh.py` (part R). NumPy 2 and SciPy from the repository's environment; one thread.

### 9.1 The formulation, and why (§2.2 item 4)

- **Unknowns:** the pressure head of every cell, and in the in-house mode one surface unknown p_s per column, which acts at
  the top face of the column's top cell. No variable switching anywhere: every cell keeps p, wet or dry, saturated or not.
- **The clay curve at saturation.** Mualem's kr has an unbounded slope as p → 0 from below when n < 2 (clay: 9.6e4 per m at
  p = −0.1 µm; kr falls to 0.79 within 0.1 mm and to 0.65 within 1 mm of saturation). On [−ε, 0] S and kr are replaced by the
  cubic Hermite curve that joins the exact value and slope at −ε to 1 with slope 0 at 0; above 0 both are 1. So S and kr are
  C1 everywhere, with bounded slopes. For clay at ε = 0.5 mm, dkr/dp peaks at 877.7 per m at p = −0.26 mm, inside the
  join (the exact curve's slope at −ε is 138 per m; the cubic's own slope rises above it). Loam peaks at 157.9 per m at
  −0.28 mm, the fill at 8.2 per m. (The first form said "at most 144 per m"; that was wrong, found by Codex.) The cubic is monotone: the ratio of the exact
  slope at −ε to the secant over [−ε, 0] tends to n for S and to n − 1 for kr, both under 3 (Fritsch–Carlson); a test
  checks monotonicity on the three materials. **ε = 0.5 mm, on in every run, both soils and the fill** (§9.5).
- **The dry surface.** On a dry surface p_s has no storage: it is fixed by the exchange equal to rain plus sheet inflow, where
  kr(p_s) spans orders of magnitude. A plain Newton step from a dry start jumps metres and no line search recovers it (the
  first smoke run stalled on its first step there). So the surface unknowns are **eliminated**: for given cell pressures,
  each column's surface equation is increasing in p_s (pond, sheet and exchange all are) and depends upslope only through the
  sheet inflow, so each has one root, found column by column from x = 0 by Newton steps kept inside a bracket (bisection
  when a step leaves it). This is done at every step's start and at every line-search point, so the surface residuals are
  zero there and the full-Jacobian step for the cells is the Newton step of the reduced system (quadratic convergence
  kept). A test drives it from p_s = −3, 0 and 0.5 m on dry, wet and ponded states.
- **The pond's start.** With the surface eliminated, the kink of h = max(p_s, 0) passes into the reduced system; where many
  columns cross it at once the line search fails. Three smoke runs stalled that way (clay unfed F1 at 0.199 d, loam
  two-storm F1 at 0.569 d, clay fed F3 at 0.089 d), each on the fill's top cells while a pond formed on the full fill; a
  replay of the first from its last accepted state passed only at dt = 1e-8 d. So the pond is **C1**: h = p_s²/(2δ) on
  [0, δ] and p_s − δ/2 above, with **δ = ε/50 = 10 µm**, tied to ε so that G4 varies both together. It lowers a pond by at
  most δ/2 (a volume under 0.005 L/m over the unit). With it, clay unfed F1 and loam two-storm F1 complete; clay fed F3 still
  stalled, and completed only with the fallback below. The ParFlow-like mode keeps ParFlow's kink.
- **A full fill's surface ponding.** The pond's width was not the whole cause: clay unfed on F2 stalled at 0.198 d with the
  pond 10, 25, 50 and 100 µm wide alike. The replay showed why. The fill's top cells are full (p about −0.6 mm, effectively
  saturated) under dry surfaces; every one carries the same residual, the rain that cannot be stored; the whole fill must rise
  about 2.5 mm until its surface ponds, across a range with almost no storage. Newton's linear model predicts a jump of
  34 mm, overshoots into the pond regime, and no line search along that direction descends, at any δ. This is the true
  physics (rain on a saturated fill ponds at once); ParFlow's top cell avoids the gap only because its pond is its pressure.
  So Newton has a **fallback, pseudo-transient continuation** (Kelley and Keyes 1998): when the line search fails, the same
  step is solved on from the current iterate with (J + diag(V / τ)) d = −R on the cells, τ grown from 1 by the ratio of
  successive max norms; once τ reaches 1e6 ordinary Newton with the line search finishes. The residual and the stop are
  unchanged, so it converges to the same solution; runs whose line search never fails are bit-identical with or without it
  (a test). From the replayed states it converged at dt 1e-6 to 1e-4 d in 16 to 34 iterations, and did not converge at
  dt 2e-7 d within 60; it runs at the failing step's own length, before any halving. The step log records each use. With it, clay unfed F2 completes (three steps used it; the smallest step after a failed attempt 1.6e-5 d).
- **One norm.** The residual is scaled by the cell volume (cells) or the column width (surface); the stop and the line search
  both use the largest scaled residual (Armijo on that max norm). This is arm B's lesson (D5 §4: an L2 line search against a
  max-norm stop).
- **Non-finite values** raise `NonFiniteError` at once, naming the unknown (state, residual, Jacobian row, Newton update,
  or the surface projection's column, where Python's scalar powers used to raise an uncaught `OverflowError`). At a step's
  start, after an accepted Newton update and in the fallback, it ends the attempt as a failed attempt with that reason, and
  the offending state is the failed iterate. In the line search a non-finite trial point is a rejected trial point (λ
  halves), as any point without descent; each one is counted in the step's log (`ls_nonfinite`, with the first message),
  the first offending state of the run is saved (`nonfinite_candidate.npz`), and a failed attempt names them in its
  reason. This is the reviewer's reading (b) of Codex's A8: no solution changes.

### 9.2 Every switch in the residual, and its test (`tests/test_model.py`)

| Switch | Where | Behaviour | Test |
|---|---|---|---|
| Saturation, p = 0 | S, kr of every cell; kr(p_s) | C1 (slope 0 from both sides) | residual continuous across ±1e-6 m; one-sided Jacobians equal one-sided differences, both sides |
| The regularisation's join, p = −ε | S, kr | C1 | the same, across −ε |
| A pond appears, p_s = 0 (in-house) | the C1 pond, joins at 0 and δ; sheet q = A h^(5/3) | C1 | the same, across 0 and across δ |
| A pond appears, top cell p = 0 (ParFlow-like) | h = max(p, 0) | C0 (kink), as ParFlow | the same, across 0 |
| Upwind choice at the surface half-cell | e: kr(p_s) when water enters the ground, else the cell's kr | the flux is 0 where the choice flips | the flux at ±1e-9 m of the flip is under 2e-9 T; and (Codex A7) on each side, at ±1e-6 m, the whole Jacobian equals a central difference whose step stays on that side, the residual is continuous across, and e changes sign: soil and fill columns, dry (p_c = −0.3 m) and ponded (p_c = 0.2 m) |
| Upwind choice on interior faces | ParFlow-like mode (V3), and the in-house upstream option (smoke only) | the flux is 0 where the choice flips | the flux at ±1e-9 m is under 2e-9 T; and (Codex A7) the same two-sided test as above on a vertical face and a horizontal face between soil cells, and on the fill's wall and base (the material interface), in both modes: 8 cases |
| None on interior faces in-house | arithmetic kr mean | smooth | the flux is linear through Phi_a = Phi_b |

The Jacobian equals central differences on dry, wet and ponded states, both soils, both modes, with and without run-on
(`test_jacobian_matches_finite_differences`, 18 cases). The V5 base head (a verification option, off in every read run) has
an upwind choice too; it is covered by the Jacobian test of the verification options only.

**The fallback's own tests** (Codex A7; `tests/test_solver.py`, on a one-unknown problem R = atan(u), where Newton's full step
overshoots from u = 3): it converges where the line search fails, to the same stop
(`test_fallback_succeeds_where_the_line_search_fails`); exhausted after its iterations, the attempt fails
(`test_fallback_exhausted_is_a_failed_attempt`); handed back to Newton, which then fails, it rejects the state above the
stop (`test_fallback_rejects_a_state_above_the_stop`); and it is inert where the line search never fails (bit-identical,
`test_fallback_is_inert_where_the_line_search_never_fails`).

### 9.3 The surface form (§2.2 item 3)

- **In-house:** p_s per column at the top face. Its equation (a volume over the step, per metre):
  dx (h(p_s) − h_old) + dt (q_out − q_in) − dt r dx + dt e = 0, with h the C1 pond (§9.1), q_out = A h^(5/3) (A = √0.02 / n_M),
  q_in from the column upslope (Q_in at x = 0, the run-on as a boundary term of the sheet), and the kinematic outlet at x = 1.
- **The exchange** into the ground: e = T_top kr_up (p_s − p_c + dz_c/2), with T_top = dx Ks_c / (dz_c/2): the half cell's
  gravity term is dz_c/2, and e > 0 means into the ground. kr_up is kr(p_s) (top cell's material) when water enters the
  ground, else kr(p_c).
- **Dry surface** (p_s ≤ 0): h = 0 and q = 0, so the equation reads e = r dx + q_in, which fixes p_s (§9.1).
- **ParFlow-like mode (V3 only):** no p_s; the top cell's pressure carries the pond, as ParFlow's OverlandFlow boundary
  (`nl_function_eval.c` 1649-1674), with rain and run-on as top fluxes of that cell.

### 9.4 Face rules (§2.2 item 2)

- **Conductance:** T = A / (d_a/(2 K_a) + d_b/(2 K_b)), the series of the two half cells (harmonic Ks at a material
  interface), on unequal cells and at the fill's walls, base and corners alike (faces only; no diagonal coupling).
- **kr on interior faces, in-house: the arithmetic mean** (kr_a + kr_b)/2 (the reviewer accepted it, with two conditions):
  - (i) on F0 and F2 smoke runs, loam and clay fed, S stays in [0.1066, 1.0000] (the lower bound is the dry fill's start)
    and no cell falls below its own starting pressure by more than 1.3e-14 m (round-off): no undershoot ahead of the front
    (`verify/diag_undershoot.py`);
  - (ii) **upstream weighting is used in two places, not one:** inside the soil only by the ParFlow-like mode (V3), and in
    the in-house mode at the surface half-cell (between p_s and the top cell's centre, §9.3). Kept because the surface
    unknown has no storage and is eliminated column by column, which needs its equation to have one root: with upstream,
    e increases with p_s on both sides of the flip; with the arithmetic mean, de/dp_s = T (k̄ + ½ g dkr_s) can be negative
    when water leaves the ground (g < 0). Accepted by the reviewer as the one exception (9.14, ruling 5).
- **Why the arithmetic mean** (smoke runs, not read): loam fed on F0, F1, F2, soil infiltration I falls 91.70, 87.59, 85.43
  L/m under upstream weighting (about first order) and 83.45, 81.90, 81.49 under the arithmetic mean (about second order),
  at the same cost; in clay fed the upstream run needed a step of 2.0e-7 d after a failure on F1 (G3's limit is 1e-7 d), the
  arithmetic one 4.4e-6 d.
- **ParFlow-like mode:** upstream kr on every face, harmonic Ks, as ParFlow.

### 9.5 The regularisation (§2.2 item 5)

Two widths, one parameter: ε = 0.5 mm for S and kr, and δ = ε/50 = 10 µm for the pond (§9.1), on in every run, loam
included. G4 runs ε/2 and ε/4 with δ = ε/50 each (0.25 mm and 5 µm; 0.125 mm and 2.5 µm). (ParFlow's K2 table has a spacing
of 0.25 mm and a zero slope at saturation; its 80,000-point check moved answers by at most 0.076 L/m.)

### 9.6 The nonlinear solver and the steps (§2.2 items 4, 7, 8)

- Newton with the exact Jacobian, assembled sparse; SciPy's `splu` (SuperLU) on every iteration; at most 20 iterations.
- Line search: λ = 1, ½, … down to 2^−10; a point is accepted when the scaled max norm falls by at least 1e-4 λ.
- Fallback when the line search fails: pseudo-transient continuation, at most 60 iterations, τ from 1 grown by the ratio of
  successive max norms, ordinary Newton once τ ≥ 1e6 (§9.1). If it fails too, the attempt fails and the step is halved.
- **Stop:** the largest scaled residual ≤ 1e-8 (a volume error under 1e-8 of each cell's volume; summed over the unit, under
  3e-8 m² per step). N9's tighter stop: 1e-9.
- **Steps:** backward Euler. Each phase starts at 1e-4 d; after an accepted step the next grows ×1.5 if Newton took at most 4
  iterations, stays if 5 to 8, shrinks ×0.7 if more; at most 0.0025 d. A failed attempt (line search, iteration limit,
  singular factor, non-finite value) is retried from the same start at half the step. A step shortened to end on a phase
  end (every reading time) is a **landing step**, logged. A failed attempt that would need a step under 1e-7 d stops the run
  as **stalled**. N9's half step: 0.00125 d.
- **One setting** for every read run, both soils, every level: tol 1e-8, ε 0.5 mm, δ = ε/50, the arithmetic kr mean
  inside, the line search and its fallback, the step rule above.

### 9.7 The meshes (§2.3)

Every level has lines on the multiples of 0.0625 m in x (so 0.375, 0.5, 0.625) and on z = 2.6875 m; each next level halves
every cell. Spacings of F0 and G0 (`mesh.py`):

- **F0** (units of 1/64 m): x, by the 16 bins: [1, 3], [4] × 4, [3, 1], [1, 3], [4], [4], [3, 1], [1, 3], [4] × 5: graded
  toward x = 0 and toward both walls. z from the top: [1, 2, 3, 4, 4, 3, 2, 1] in the fill's 0.3125 m (graded toward the
  surface and the fill's base), then [1, 2, 3], [4] × 18 (to a depth of about 1.53 m), [8, 16, 32, 38]. Top cell 15.6 mm.
- **G0** (units of 1/32 m): x uniform, 32 cells; z from the top: [1] × 48 (to 1.5 m), then [2, 4, 8, 16, 18]. No grading in x
  and none toward the surface: a clearly different path. Top cell 31.25 mm.

| Level | nx × nz | Cells | Unknowns (in-house) | Top cell | Smallest x cell |
|---|---|---|---|---|---|
| F0 | 21 × 33 | 693 | 714 | 15.6 mm | 15.6 mm |
| F1 | 42 × 66 | 2,772 | 2,814 | 7.8 mm | 7.8 mm |
| F2 | 84 × 132 | 11,088 | 11,172 | 3.9 mm | 3.9 mm |
| F3 | 168 × 264 | 44,352 | 44,520 | 2.0 mm | 2.0 mm |
| G0 | 32 × 53 | 1,696 | 1,728 | 31.3 mm | 31.3 mm |
| G1 | 64 × 106 | 6,784 | 6,848 | 15.6 mm | 15.6 mm |
| G2 | 128 × 212 | 27,136 | 27,264 | 7.8 mm | 7.8 mm |

### 9.8 The meters (§2.2 item 9; `meters.py`)

As registered, from the residual's own face flows at each accepted step's end (backward Euler: flow × dt is the step's
volume). In-house, e is the top-face exchange of the residual; ParFlow-like, the surface balance (the record's reader). C over
the channel's columns, I over the 0.75 m of soil; UNIT-0's channel position apart (I_ch). X face by face and step by step,
outward = fill → soil, walls and base apart, gross out and in, net. Q, pond, run-on. S_f = Σ φ S V over the fill (the Ss
part apart). ψ_b: the two cells that touch x = 0.5 m in the fill's lowest layer, plus half that layer's thickness. t95 by the
record's `first_time`. The 16 bins and bin 1 ("the first 0.0625 m"); the first column apart. The four regions' storage.
Balances as the largest |cumulative imbalance|, unit and fill. Added by the reviewer's G2 amendment: the fill's total intake
F = C + gross X in, and bin 6 and Xin reported per level (§9.12).

Added after Codex's read (§9.16):

- **Applied run-on and the run-on gap** (A2; G0 uses it). As `unitcell_read.applied_run_on`: the first column's top cell's
  soil-side intake (its storage change plus dt times its outflow through its subsurface faces) minus what the column's
  surface balance supplies without run-on (rain on the column, minus the sheet out of it, minus its pond's change). It uses
  neither the residual's exchange e nor the run-on term, so it checks both equations of the first column. The gap is
  run-on minus applied run-on, cumulative; the summary gives its largest |value| over the run (`worst_runon_gap_L`). In
  the first form this meter was never updated and read 0 (150 L/m run-on, 0 applied). In the meter tests (F0 and
  (1, 1), 0.03 d of fed storm) the gap is 2e-9 L/m in-house and 4e-8 L/m ParFlow-like; the three identity runs read 150 L/m
  applied against 150 L/m run-on.
- **X in four parts** (A6): wall out, wall in, base out, base in, beside gross out, gross in and net.
- **The series** (A6): every accepted step's row has every cumulative volume (C, I, I_ch, Q, rain, run-on, applied run-on and
  its gap, the four X parts, gross X and net X), the four regions' storage, S_f, its Ss part, ψ_b, the two balances, and the
  state's extremes. It is written as it goes (`series.jsonl`) and as `series.npz` at the end.
- **Admissibility** (§3; A6): over every accepted state, the smallest and largest S and p, the smallest and largest surface
  pressure (in-house p_s; ParFlow-like the top cell's p), the smallest pond depth, and the largest fall of any cell's p below
  its start, each with its cell (i, j, depth) and time (`summary.json` → `admissibility`).
- **Deep pressure change** (the reviewer's B3, because V5's first form showed errors of 55 to 99 mm in coarse cells at a
  water table): the largest |p − p_start| over the run in the cells whose centre is deeper than 1.53 m (F's graded base
  cells; on G the cells below 1.5 m), with its cell and time (`summary.json` → `deep_dp_max`). The record lists it per run.
  No gate.

### 9.9 Verification (§2.4; the final pass in `~/parflow-runs/unit2d/verify4/`)

Four passes were run: `verify/` (before the C1 pond), `verify2/` (with the pond, before the fallback), `verify3/` (before
Codex's fixes) and `verify4/` (the final code, after them; 18:20 to 18:28, about 450 s, `verify_all.sh` stopping at any
failure). All four pass every step. Every value of V2, V4, V5, V6 and the undershoot diagnostic, and all 147 of V3's
values, are identical in `verify3/` and `verify4/`. V3's comparison was also run in the strict form on `verify3/`'s runs
(`verify4/v3_strict_on_verify3_runs.json`): it passes. The bit-identity runs (§9.16) are in `smoke/s13_identity/`.

| Step | Result | Passes |
|---|---|---|
| V1 | 158 tests (`verify4/v1_v7_tests.txt`): the curves against ParFlow's formulas (`problem_saturation.c`, `problem_phase_rel_perm.c`, transcribed) to 1e-12; their derivatives against finite differences; the Jacobian against central differences (18 cases); the switch tests, two-sided (§9.2); the fallback's tests; the surface elimination; the meters' closure (unit and fill balances, bins, regions, X parts, applied run-on); the run's files under the cap; the driver; the verification gate (§9.16) | yes |
| V2 | no rain, 0.9 d, F0, F2, G0, loam and clay: largest pressure change 0 m; largest face flux 2.7e-18 m/d; the surface exchange 0 | yes |
| V3 | ParFlow-like mode against `m_record.json` (9 gated runs), strict form (every registered metric on both sides: 15 per UNIT run, 6 per UNIT-0 run; t95 reached on both): largest volume difference 0.0777 L/m (loam fed (4, 1), net X at the storm's end; mark 0.629); largest fraction of its mark 0.132 (loam fed (2, 2), I at the end: −0.0658 against 0.498); every row inside; ψ_b within 1.2e-8 m, t95 within 1.5e-4 d, S_f max equal (the full fill). Clay (reported): (1, 1) and (2, 2) complete and are inside ((2, 2) stalled in the first two passes, before the fallback). The fallback was used by 7 of the 11 runs (1 to 9 steps each). (The first form said "largest difference 0.069 L/m"; that was the largest of one run, not of all; found by Codex.) | yes |
| V4 | as amended (9.10), with the C1 pond on: steady outflow 1e-9; steady outlet depth 6e-10; rate over [0.1, 0.6] t_c within 1.4e-6 (F2); cumulative error 0.0254, 0.0128, 0.0065 on F0, F1, F2 (halving per level); at t_c the F2 rate error is −6.3 %, so the amended form passes and the original form would not (§9.10) | yes |
| V5 | steady flux down to a water table (loam 0.1, clay 0.05 m/d), graded z: largest error 0.72 and 0.18 mm (loam), 0.85 and 0.31 mm (clay), on F0's and F1's spacing | yes (see the note) |
| V6 | saturated flow through fill and loam, F1's mesh: in series 1.499566098 against 1.499566098 m²/d (1.1e-11); side by side 1296.375 against 1296.375 (1.4e-14) | yes |
| V7 | a run capped at 3 s is killed; no process is left; no summary written. With A1 (§9.16): a run killed at 10 s keeps its settings, 90 steps, 90 series rows and a checkpoint; a run killed at 10 s during failed attempts keeps its 8 failed attempts, its failed iterate and checkpoints written during the attempts | yes |

**Note on V5.** The first form used F's z spacing as it is (fine at the top, coarse at the base) with the water table at the
base: errors 54.7 and 20.2 mm (loam), 98.9 and 45.5 mm (clay), all in the two bottom cells (0.30 m each at F1), where the
profile goes from p = 0 to its drained value; above 1.2 m the error was under 2e-5 m (upstream weighting there: 9.0 mm). V5
leaves the column's grading to the builder; it was rerun with the same spacing turned over (fine at the water table); the
reviewer can weigh the change. **A lapse:** the first form wrote `verify/v5.json`, and the rerun overwrote it, against the
rule that a written result is not rewritten; the first form's numbers above are from its printed output. The later passes
wrote `verify2/v5.json` and `verify3/v5.json` once each. In the read runs the water table (0.35 m above the base)
sits in the coarse deep cells. **The first form of this note said that no flux reaches them in any run. That was not
checked, and it is wrong.** In the identity runs after the fixes (smoke, not read), clay fed on F0 changes the pressure of
the first graded cells (depth 1.59 m) by 1.03 m and of the cell that holds the water table (depth 2.70 m) by 0.20 m by the
event's end; the front passes 1.53 m at 0.54 d. Loam two-storm on F1 changes the first graded cell (1.56 m) by 0.17 m and
nothing deeper. So in clay the wetting front reaches the water table, where V5's first form showed the coarse cells' errors.
Every read run reports its deep change (§9.8; the reviewer's B3); the record lists them. No gate: G1 halves those cells.

### 9.10 The reviewer's amendment to V4 (2026-12-18, after the builder's probe and before any read run)

The builder's probe (a sealed plane, first-order upwind sheet, backward Euler): the rate error sits at the corner of the
analytic rise (t_c = 7.7e-4 d = 67 s; steady depth 0.39 mm). At 16 columns and dt = t_c/400 it is 0 to 0.1 % up to 0.65 t_c,
−0.6 % at 0.75, −2.7 % at 0.85, −8.1 % at 0.95, −14 % at t_c; at 0.95 t_c it falls slowly with the spacing (−8.1, −5.1, −3.0,
−1.7 % at 16, 32, 64, 128 columns); the cumulative outflow over [0.2, 2] t_c is within 2.9, 1.5, 0.76, 0.38 % of r L t_c. The
reviewer kept the first-order upwind sheet in both modes and amended V4 to the five items in its header (`verify/v4_sheet.py`).
V4's step is t_c / 400, fixed before reading; the read runs use their own step rule. **Plainly: at t_c the F2 rate error is
−6.3 % (Codex recomputed −6.28 % from the saved series). V4 passes the amended form, not the original form ("at ten times
spread over the rise, within 2 %").** At the read runs' largest step
(0.0025 d = 216 s, over three times t_c) the sheet's rise is not resolved in time: each step sees the sheet near its own
balance for that step, which moves the outflow's timing within a step, not its volume over a reading interval.

### 9.11 Interpretations accepted by the reviewer (2026-12-18)

(a) V3 uses the in-house curves with ε = 0.5 mm, not ParFlow's table (row 2b: the table moves loam answers by at most 0.05 L/m).
(b) "The first 0.0625 m" is bin 1; the first column is reported apart. (c) V6's 1e-6 is relative. (d) The rule's addition
is in `readrule.py`, with a test that it reproduces `unitmesh_marks.py`'s readings on the record's own series wherever the
addition does not apply (it applies to five entries there, each with every difference under 1 % of its mark: p_top_f_max on
the diagonal and the two-storm series, S_f max on depth-only and across-only, bin 13 across-only).

### 9.12 The reviewer's amendment to G2 (2026-12-18, before any read run)

**Made after the in-house smoke values (F2: C 199.2, Xin 9.3, C + Xin 208.5) were seen by both the builder and the
reviewer.** A reader can weigh it accordingly. Its ground rests on ParFlow's runs alone (`m_record.json`, recomputed by the
reviewer): at fixed dz, ParFlow's across-only series moves C by 30 L/m while C + Xin stays within 0.9 L/m (190.97 to 191.85),
and bin 6 and Xin follow dz/dx on all three series (unfed diagonal: bin 6 28.24, 33.63, 37.13, 39.57; Xin 40.75, 46.93, 50.31,
52.51; C + Xin 148.72, 153.58, 155.48, 156.28). So the split of the fill's intake between C and Xin depends on the cell's
aspect in ParFlow, and the diagonal's estimates for C and net X are limits at aspect 1, not shown path-independent. The record
said as much ("no other refinement path is shown to lead to the same limit"); the reviewer should not have gated on them.

1. G2 rows removed: loam fed C at the end; loam fed net X at the end; loam unfed I at the end (bin 6 carries the same route
   there and grows from 28 to 40 L/m along the diagonal). They move to the "reference not established" table with the reason
   "depends on the refinement path in ParFlow".
2. G2 rows added: the fill's total intake F = C + gross X in (= C + X out − X net) at the event's end, loam fed and loam unfed,
   against ParFlow's diagonal series. The reference is the estimate §4's rule gives from the series at full precision, with
   the rule's mark; if the rule gives no estimate, the row is "reference not established" and does not gate (computed below).
3. F joins G1's and G1b's quantities for N1, N2, N5 and N6: it must self-converge and be path-independent in-house too. C,
   net X and I stay in G1 and G1b as written: the in-house split must converge on both of its own families, or the solver has
   the same defect.
4. All other G2 rows stand: gross X out, C + I, Q, ψ_b, S_f, unfed C + I, unfed gross X out, unfed t95.
5. Part R gains four ParFlow runs, information only, same caps: loam UNIT long fed and unfed at (1, 16) and (1, 32) (K2; B1
   where K2 stalls). The prediction, fixed before they ran: if the route fades with dz/dx, ParFlow's depth-only C rises and its
   bin 6 and Xin fall toward the in-house values at W. The record reports ParFlow's depth-only C by §4's rule beside the
   in-house C at W, and says whether they are within the mark. Part R's budget stays 1.5 h; if short, the fed pair first.
6. The record reports, per level and family, bin 6, Xin, C and F for N1 and N2, beside ParFlow's three series.

The two references, computed with `unitmesh_marks.py` from ParFlow's diagonal series at full precision (`m_record.json`):

| Case | F = C + gross X in at the end, (1, 1) to (8, 8) [L/m] | Rule's reading | Reference (estimate) | Mark |
|---|---|---|---|---|
| loam fed | 190.9660, 200.1696, 204.4616, 206.5781 | inside the mark by estimate at (8, 8); p 1.1005 and 1.0200 | **208.6370** ± 0.4246 | 4.1316 |
| loam unfed | 148.7227, 153.5848, 155.4824, 156.2758 | settled at (2, 2); estimate from p 1.3573 and 1.2581 | **156.8459** ± 0.1486 | 3.1255 |

**The corner caution, to test and not assume.** Where the pond reaches the fill's edge while the fill's top is not saturated,
the pressure jumps at the corner in the continuum, and in a linear medium the flux around such a corner grows like the
logarithm of 1/h. If the in-house bin 6, Xin or C change by a near-constant amount per halving on F0–F3, the record says so,
and G1 reads "not established" for them. The mesh is not graded around it after the first read run.

### 9.13 Smoke runs (all in `~/parflow-runs/unit2d/smoke/`; none read for any gate)

Every smoke run, in run order within each folder (outcome, accepted steps / failed attempts, the smallest step after a failed attempt, wall time). `sweep/` is the robustness sweep before the fallback; `sweep2/` after it; `s12_identity/` the bit-identity check. `sweep2/clay_fed_F3` was stopped by the builder after a few seconds (a duplicate of `s11_clay_fed_F3` on the same code); it has no summary.
A blank kr mean is upstream (the default before the arithmetic mean was introduced); δ 0 is the exact pond kink (before the
C1 pond).

| Run | Mesh | Case | kr mean | δ [m] | Outcome | Steps / failed | Smallest step after a failure [d] | Wall [s] |
|---|---|---|---|---|---|---|---|---|
| s10_clay_unfed_F2_d1e-4 | F2 | clay unit long unfed | arithmetic | 0.0001 | stalled at 0.1982 d | 402 / 15 | 1.8e-07 | 53.2 |
| s10_clay_unfed_F2_d2.5e-5 | F2 | clay unit long unfed | arithmetic | 2.5e-05 | stalled at 0.1983 d | 397 / 18 | 1.3e-07 | 54.3 |
| s10_clay_unfed_F2_d5e-5 | F2 | clay unit long unfed | arithmetic | 5e-05 | stalled at 0.1982 d | 423 / 18 | 1.8e-07 | 56.7 |
| s11_clay_fed_F3 | F3 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 2328 / 8 (2 fallback) | 1.1e-06 | 1234.1 |
| s11_clay_unfed_F2 | F2 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 1398 / 8 (3 fallback) | 1.6e-05 | 158.0 |
| s1_loam_fed_F0 | F0 | loam unit long fed |  | 0 | stalled at 0.0000 d | 0 / 10 | 2.0e-07 | 0.1 |
| s2_loam_fed_F0 | F0 | loam unit long fed |  | 0 | completed at 0.1000 d | 71 / 0 | – | 0.4 |
| s3_clay_fed_F0 | F0 | clay unit long fed |  | 0 | completed at 0.9000 d | 526 / 5 | 6.3e-05 | 3.4 |
| s3_loam_fed_F0 | F0 | loam unit long fed |  | 0 | completed at 0.9000 d | 428 / 9 | 1.6e-05 | 2.5 |
| s4_loam_fed_F1 | F1 | loam unit long fed |  | 0 | completed at 0.9000 d | 496 / 14 | 1.2e-06 | 11.7 |
| s4_loam_fed_F2 | F2 | loam unit long fed |  | 0 | completed at 0.9000 d | 639 / 8 | 3.2e-06 | 68.2 |
| s5_loam_fed_F0_arith | F0 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 429 / 8 | 3.2e-05 | 2.2 |
| s5_loam_fed_F1_arith | F1 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 475 / 7 | 1.8e-05 | 10.1 |
| s5_loam_fed_F2_arith | F2 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 598 / 6 | 4.4e-06 | 60.3 |
| s6_clay_fed_F0_arithmetic | F0 | clay unit long fed | arithmetic | 0 | completed at 0.9000 d | 650 / 53 | 4.9e-06 | 5.3 |
| s6_clay_fed_F0_upstream | F0 | clay unit long fed | upstream | 0 | completed at 0.9000 d | 526 / 5 | 6.3e-05 | 3.4 |
| s6_clay_fed_F1_arithmetic | F1 | clay unit long fed | arithmetic | 0 | completed at 0.9000 d | 1027 / 39 | 4.4e-06 | 29.0 |
| s6_clay_fed_F1_upstream | F1 | clay unit long fed | upstream | 0 | completed at 0.9000 d | 978 / 15 | 2.0e-07 | 24.9 |
| s7_clay_fed_F3 | F3 | clay unit long fed | arithmetic | 0 | stalled at 0.0887 d | 658 / 11 | 1.9e-07 | 352.4 |
| s7_clay_two_F1 | F1 | clay unit two fed | arithmetic | 0 | completed at 1.1000 d | 1736 / 119 | 1.4e-06 | 51.4 |
| s7_clay_unfed_F1 | F1 | clay unit long unfed | arithmetic | 0 | stalled at 0.1992 d | 258 / 21 | 1.0e-07 | 9.1 |
| s7_clay_unit0_F0 | F0 | clay unit0 long unfed | arithmetic | 0 | completed at 0.9000 d | 543 / 48 | 4.9e-06 | 4.1 |
| s7_loam_fed_F3 | F3 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 883 / 17 | 2.7e-07 | 413.2 |
| s7_loam_fed_G0 | G0 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 421 / 5 | 1.1e-04 | 4.8 |
| s7_loam_fed_G2 | G2 | loam unit long fed | arithmetic | 0 | completed at 0.9000 d | 565 / 6 | 1.8e-05 | 141.2 |
| s7_loam_two_F1 | F1 | loam unit two fed | arithmetic | 0 | stalled at 0.5689 d | 385 / 20 | 1.5e-07 | 10.8 |
| s7_loam_unit0_F0 | F0 | loam unit0 long unfed | arithmetic | 0 | completed at 0.9000 d | 406 / 1 | 5.0e-05 | 1.4 |
| s8_clay_unfed_F1 | F1 | clay unit long unfed | arithmetic | 0 | stalled at 0.1992 d | 258 / 21 | 1.0e-07 | 9.2 |
| s9_clay_unfed_F1 | F1 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 871 / 23 | 2.6e-06 | 25.7 |
| s9_loam_two_F1 | F1 | loam unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 631 / 16 | 4.9e-06 | 15.8 |
| sweep/clay_fed_F0 | F0 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 696 / 75 | 5.5e-06 | 6.9 |
| sweep/clay_fed_F1 | F1 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 1044 / 42 | 1.3e-06 | 31.0 |
| sweep/clay_fed_F2 | F2 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 1614 / 12 | 2.9e-06 | 180.2 |
| sweep/clay_fed_F3 | F3 | clay unit long fed | arithmetic | 1e-05 | stalled at 0.0887 d | 630 / 13 | 1.0e-07 | 387.3 |
| sweep/clay_fed_G0 | G0 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 803 / 27 | 9.6e-06 | 12.2 |
| sweep/clay_fed_G1 | G1 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 1240 / 4 | 1.5e-05 | 83.7 |
| sweep/clay_two_F1 | F1 | clay unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 1826 / 161 | 1.3e-06 | 57.0 |
| sweep/clay_two_F2 | F2 | clay unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 2779 / 60 | 4.9e-07 | 348.6 |
| sweep/clay_unfed_F0 | F0 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 675 / 83 | 5.3e-06 | 7.2 |
| sweep/clay_unfed_F1 | F1 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 871 / 23 | 2.6e-06 | 26.8 |
| sweep/clay_unfed_F2 | F2 | clay unit long unfed | arithmetic | 1e-05 | stalled at 0.1982 d | 434 / 14 | 1.9e-07 | 56.2 |
| sweep/clay_unfed_G0 | G0 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 698 / 29 | 1.0e-05 | 10.5 |
| sweep/clay_unfed_G1 | G1 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 1176 / 17 | 2.1e-05 | 79.7 |
| sweep/clay_unit0_F0 | F0 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 548 / 58 | 7.0e-06 | 4.4 |
| sweep/clay_unit0_F1 | F1 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 702 / 96 | 7.0e-06 | 24.8 |
| sweep/clay_unit0_F2 | F2 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 737 / 107 | 4.4e-06 | 121.2 |
| sweep/loam_fed_F0 | F0 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 431 / 9 | 1.6e-05 | 3.0 |
| sweep/loam_fed_F1 | F1 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 475 / 7 | 9.2e-06 | 11.3 |
| sweep/loam_fed_F2 | F2 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 589 / 10 | 1.7e-06 | 61.8 |
| sweep/loam_fed_G0 | G0 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 421 / 5 | 1.1e-04 | 5.2 |
| sweep/loam_fed_G1 | G1 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 455 / 7 | 4.0e-05 | 24.6 |
| sweep/loam_two_F1 | F1 | loam unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 631 / 16 | 4.9e-06 | 16.1 |
| sweep/loam_two_F2 | F2 | loam unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 807 / 27 | 1.3e-06 | 88.1 |
| sweep/loam_unfed_F0 | F0 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 393 / 2 | 7.5e-05 | 2.0 |
| sweep/loam_unfed_F1 | F1 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 424 / 2 | 7.5e-05 | 8.6 |
| sweep/loam_unfed_F2 | F2 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 489 / 3 | 5.0e-05 | 43.7 |
| sweep/loam_unfed_G0 | G0 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 398 / 3 | 1.9e-05 | 4.4 |
| sweep/loam_unfed_G1 | G1 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 421 / 2 | 2.5e-05 | 19.8 |
| sweep/loam_unit0_F0 | F0 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 406 / 1 | 5.0e-05 | 1.6 |
| sweep/loam_unit0_F1 | F1 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 383 / 0 | – | 5.4 |
| sweep/loam_unit0_F2 | F2 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 386 / 0 | – | 25.2 |
| sweep2/clay_fed_F0 | F0 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 556 / 4 (7 fallback) | 1.2e-04 | 5.3 |
| sweep2/clay_fed_F1 | F1 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 960 / 12 (3 fallback) | 8.1e-06 | 28.6 |
| sweep2/clay_fed_F2 | F2 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 1468 / 6 (4 fallback) | 5.7e-06 | 167.5 |
| sweep2/clay_fed_F3 | F3 | clay unit long | | | capped or no summary | | | 0.0 |
| sweep2/clay_fed_G0 | G0 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 840 / 11 (7 fallback) | 1.2e-05 | 13.6 |
| sweep2/clay_fed_G1 | G1 | clay unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 1251 / 2 (2 fallback) | 4.1e-05 | 85.3 |
| sweep2/clay_two_F1 | F1 | clay unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 1680 / 92 (21 fallback) | 8.1e-06 | 70.8 |
| sweep2/clay_two_F2 | F2 | clay unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 2679 / 35 (9 fallback) | 5.5e-06 | 343.8 |
| sweep2/clay_unfed_F0 | F0 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 521 / 11 (9 fallback) | 2.1e-05 | 5.6 |
| sweep2/clay_unfed_F1 | F1 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 839 / 15 (6 fallback) | 1.4e-05 | 27.3 |
| sweep2/clay_unfed_F2 | F2 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 1398 / 8 (3 fallback) | 1.6e-05 | 159.3 |
| sweep2/clay_unfed_G0 | G0 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 659 / 16 (3 fallback) | 1.1e-05 | 11.4 |
| sweep2/clay_unfed_G1 | G1 | clay unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 1114 / 4 (10 fallback) | 5.9e-05 | 78.9 |
| sweep2/clay_unit0_F0 | F0 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 478 / 20 (13 fallback) | 7.0e-06 | 3.2 |
| sweep2/clay_unit0_F1 | F1 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 646 / 72 (14 fallback) | 7.0e-06 | 22.4 |
| sweep2/clay_unit0_F2 | F2 | clay unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 722 / 100 (4 fallback) | 4.7e-06 | 121.6 |
| sweep2/loam_fed_F0 | F0 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 417 / 2 (2 fallback) | 8.4e-05 | 2.6 |
| sweep2/loam_fed_F1 | F1 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 475 / 7 | 9.2e-06 | 11.0 |
| sweep2/loam_fed_F2 | F2 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 590 / 8 (3 fallback) | 1.1e-06 | 61.7 |
| sweep2/loam_fed_G0 | G0 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 408 / 0 (2 fallback) | – | 4.7 |
| sweep2/loam_fed_G1 | G1 | loam unit long fed | arithmetic | 1e-05 | completed at 0.9000 d | 455 / 7 | 4.0e-05 | 24.6 |
| sweep2/loam_two_F1 | F1 | loam unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 619 / 12 (2 fallback) | 9.2e-06 | 15.3 |
| sweep2/loam_two_F2 | F2 | loam unit two fed | arithmetic | 1e-05 | completed at 1.1000 d | 776 / 12 (5 fallback) | 1.1e-06 | 87.9 |
| sweep2/loam_unfed_F0 | F0 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 393 / 1 (1 fallback) | 1.3e-03 | 2.1 |
| sweep2/loam_unfed_F1 | F1 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 421 / 1 (1 fallback) | 1.3e-03 | 8.4 |
| sweep2/loam_unfed_F2 | F2 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 481 / 2 (2 fallback) | 4.4e-04 | 43.8 |
| sweep2/loam_unfed_G0 | G0 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 393 / 0 (1 fallback) | – | 4.0 |
| sweep2/loam_unfed_G1 | G1 | loam unit long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 417 / 0 (1 fallback) | – | 18.9 |
| sweep2/loam_unit0_F0 | F0 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 406 / 1 | 5.0e-05 | 1.6 |
| sweep2/loam_unit0_F1 | F1 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 383 / 0 | – | 5.4 |
| sweep2/loam_unit0_F2 | F2 | loam unit0 long unfed | arithmetic | 1e-05 | completed at 0.9000 d | 386 / 0 | – | 25.1 |

- **Looked at beyond completion and cost:** the readings of s3 to s6 (loam and clay fed, F0 to F2, both face rules), which
  led to the face rule (§9.4); the bins, Xin and C of s4/s5 on F2 beside the V3 run at (4, 4), which led to the G2 finding
  (§9.12); the replayed stall states (s8, s10, the sweep's clay unfed F2), which led to the C1 pond and the fallback (§9.1);
  S's bounds and the undershoot (§9.4); after the fixes, the three identity runs' deep pressure change, applied run-on,
  admissibility and cost counters (§9.8, §9.9, §9.16). Nothing else was read. F0 and G0 were fixed before any of them and not changed.
- **Cost on this laptop** (one thread, other runs sharing the machine): see the table below.

| Case | Level | Cells | Outcome | Wall [s] | Assembly [s] | Linear solves [s] | Fallback uses |
|---|---|---|---|---|---|---|---|
| loam fed | F0 | 693 | completed | 2.6 | 1.5 | 0.7 | 2 |
| loam fed | F1 | 2,772 | completed | 11.0 | 4.6 | 5.5 | 0 |
| loam fed | F2 | 11,088 | completed | 61.7 | 20.1 | 37.7 | 3 |
| loam fed | F3 | 44,352 | completed (before the fallback) | 413.2 | 96.8 | 298.9 | – (no fallback then) |
| loam fed | G0 | 1,696 | completed | 4.7 | 2.0 | 2.1 | 2 |
| loam fed | G1 | 6,784 | completed | 24.6 | 8.2 | 14.7 | 0 |
| loam unfed | F0 | 693 | completed | 2.1 | 1.1 | 0.6 | 1 |
| loam unfed | F1 | 2,772 | completed | 8.4 | 3.1 | 4.4 | 1 |
| loam unfed | F2 | 11,088 | completed | 43.8 | 13.2 | 27.5 | 2 |
| loam unfed | G0 | 1,696 | completed | 4.0 | 1.7 | 1.8 | 1 |
| loam unfed | G1 | 6,784 | completed | 18.9 | 5.6 | 11.6 | 1 |
| loam UNIT-0 | F0 | 693 | completed | 1.6 | 0.8 | 0.4 | 0 |
| loam UNIT-0 | F1 | 2,772 | completed | 5.4 | 1.8 | 2.9 | 0 |
| loam UNIT-0 | F2 | 11,088 | completed | 25.1 | 6.8 | 15.9 | 0 |
| clay fed | F0 | 693 | completed | 5.3 | 3.2 | 1.4 | 7 |
| clay fed | F1 | 2,772 | completed | 28.6 | 10.6 | 16.0 | 3 |
| clay fed | F2 | 11,088 | completed | 167.5 | 41.1 | 119.0 | 4 |
| clay fed | F3 | 44,352 | completed | 1234.1 | 212.3 | 984.2 | 2 |
| clay fed | G0 | 1,696 | completed | 13.6 | 5.6 | 6.6 | 7 |
| clay fed | G1 | 6,784 | completed | 85.3 | 21.1 | 60.1 | 2 |
| clay unfed | F0 | 693 | completed | 5.6 | 3.1 | 1.6 | 9 |
| clay unfed | F1 | 2,772 | completed | 27.3 | 10.0 | 15.0 | 6 |
| clay unfed | F2 | 11,088 | completed | 159.3 | 37.6 | 115.1 | 3 |
| clay unfed | G0 | 1,696 | completed | 11.4 | 4.8 | 5.4 | 3 |
| clay unfed | G1 | 6,784 | completed | 78.9 | 20.3 | 54.6 | 10 |
| clay UNIT-0 | F0 | 693 | completed | 3.2 | 1.9 | 0.8 | 13 |
| clay UNIT-0 | F1 | 2,772 | completed | 22.4 | 9.5 | 11.6 | 14 |
| clay UNIT-0 | F2 | 11,088 | completed | 121.6 | 39.1 | 78.2 | 4 |
| loam two-storm fed | F1 | 2,772 | completed | 15.3 | 6.5 | 7.6 | 2 |
| loam two-storm fed | F2 | 11,088 | completed | 87.9 | 30.0 | 52.5 | 5 |
| clay two-storm fed | F1 | 2,772 | completed | 70.8 | 20.5 | 43.1 | 21 |
| clay two-storm fed | F2 | 11,088 | completed | 343.8 | 84.3 | 244.8 | 9 |

- **The two time columns are partial counters** (Codex A11). The code that made this table counted as "assembly" the
  line-search evaluations together with their surface projections and the evaluation after each accepted Newton update, but
  not each attempt's first evaluation nor any evaluation of the fallback; it counted as "linear solves" Newton's
  factorizations but not the fallback's. So the columns are not a clean split of the wall time, and the first form's
  "shares" sentence (linear solves 45 to 80 %, assembly 17 to 43 %) describes these partial counters only. From the fixes
  on, every run's `summary.json` → `cost` counts every residual evaluation (assembly), every surface projection, every
  factorization with its solve (linear), and the meters, each with its time and count, and the remainder (`other_s`).
- **Which timings had the machine to themselves:** clay fed F3 (1,234 s, `s11`) and every `sweep2` run from clay unfed F2
  on (17:37 to 17:53) ran alone. Loam fed F3 (413 s, `s7`) ran beside part R's ParFlow runs (§9.18). The `sweep2` runs from
  loam fed F0 to clay fed F2 (17:28 to 17:37) ran beside the `verify3` pass (V3's ParFlow-like runs, then V4 to V6 and the
  undershoot diagnostic).
- **Plainly, for G5 (120 s per long storm, 240 s per two-storm, at W):** on F1 every case is far inside (largest: clay
  two-storm 71 s, clay fed 29 s). On F2 loam is inside (fed 62 s, two-storm 88 s) but clay is not: clay fed 168 s, clay
  unfed 159 s, clay UNIT-0 122 s, clay two-storm 344 s. So if W is F2, G5 fails for clay. F3 is far outside for both soils
  (loam fed 413 s, clay fed 1,234 s). These are smoke timings with other runs sharing the machine at times; N11 measures
  them alone.
- Fallback uses: accepted steps that went through the fallback, read from each step log's `block` (the summary's own count
  was added after the sweep). Loam F3 ran before the fallback existed.


### 9.14 The reviewer's rulings on the late additions (2026-12-18, before any read run)

1. **The C1 pond** is part of the one declared regularisation (δ = ε/50, varied with ε in G4). Its effect on the sheet: at a
   given p_s above δ the depth is lowered by δ/2 = 5 µm, 1.3 % of the steady outlet depth 0.39 mm, so the sheet's discharge
   at that p_s is about 2.1 % lower (q ∝ h^(5/3)); at steady state the sheet carries the same q at a p_s raised by δ/2, so
   steady volumes do not move, and the pond volume is lowered by at most δ/2 per metre of width (under 0.005 L/m). V4 passes
   with it on. The pond the meters report is the smoothed h, the one the residual stores, so the balance closes on it.
2. **The pseudo-transient fallback** is part of the one setting (the residual and the stop are unchanged). Each use is logged
   with its time, the block of the largest residual, the length of its τ history and its final norm (`steps.csv`: `block`
   starts with "ptc", `ptc_iters`, `ptc_norm`); each run reports its count (`summary.json`: `fallback_uses`,
   `fallback_accepted`); a step that converges through it passes the same stop as any other. A run whose step falls under
   1e-7 d after a failed attempt fails G3. It is not a revision (it came before any read run).
3. **V1 to V7 on the final code**, earlier passes kept and reported (9.9). Build and smoke run time used: about 7,370 s of the
   3 h (smoke runs 6,037 s; V3's runs 428 s over three passes; V2, V4, V5, V6, the undershoot diagnostic and V7 about 900 s).
   Part R's 1,083 s are counted against its own 1.5 h. After Codex's fixes, about 580 s more (the identity runs 21 s,
   `verify4/` about 450 s, test suites about 110 s): about 7,950 s of the 3 h in all.
4. **Amendment to §7 and N9:** N5's two floor runs at F3 (half the largest step; the ten times tighter stop) are capped at
   55 min each instead of 30, because clay fed at F3 took 1,234 s at the registered step (smoke `s11_clay_fed_F3`). Every
   other cap stands, and no run exceeds an hour. If one of them is capped, clay's floor at F3 is "not measured" and G1 fails
   for clay as written.
5. **Upwind weighting at the surface half-cell** is accepted as the one exception: inside the soil, upstream weighting is used
   only by the ParFlow-like mode. The argument: the surface unknown has no storage and is eliminated column by column, which
   needs its equation to have one root. With upstream, e = T kr_up (p_s − p_c + dz_c/2) increases with p_s on both sides of
   the switch: for inflow de/dp_s = T (kr(p_s) + g kr'(p_s)) with g ≥ 0 and kr' ≥ 0; for outflow de/dp_s = T kr(p_c) > 0.
   With the arithmetic mean, de/dp_s = T (k̄ + ½ g kr'(p_s)) can be negative when g < 0. Tested:
   `test_the_exchange_increases_with_p_s_across_the_upwind_switch` (both soils, soil and fill columns, five cell pressures,
   p_s from 0.1 m below to 0.1 m above the switch).

The reviewer's verdict after Codex's read (2026-12-18, before any read run) added these:

6. **Amendment to §7, on the reviewer's initiative from the smoke timings:** N8 (clay two-storm fed) at F3 is capped at 55
   min instead of 30. Clay two-storm took 344 s on F2; the factor 7.4 seen from F2 to F3 in clay fed gives about 2,500 s, so a
   30 min cap would fail G3 by the cap and not by the solver. The same rule as ruling 4; no run over an hour.
7. **Budget and concurrency:** run time for §7 is the sum of the runs' process wall times (`cap.json`), as the builder counts
   it. Two runs at once is the rule for N1 to N10; N11 runs alone. Before a launch the full caps of the running runs are
   reserved; a new run's cap is the smaller of its own and what is left; with under 60 s left it does not start.
8. **G3 and caps:** a run that reaches its registered cap has not completed; it counts as not complete under G3 and as
   missing for its row. A run stopped by a cap that the budget shortened is labelled "stopped by the budget" in the ledger
   and the record, and counts as missing for its row (outcome row 2, Incomplete); it is not a G3 failure. The two are not
   mixed.
9. **Non-finite trial points:** reading (b) of Codex's A8 (§9.1): they stay rejected trial points, logged by name, the first
   candidate kept; no solution changes.
10. **The record** carries, beside every gate table, the smoke values that were seen before the read runs (§9.13's "looked
    at" list), so that a reader can weigh the amendments. It also gives V5's first form (its four numbers and the overwrite,
    §9.9) and lists every read run's deep pressure change (§9.8).

### 9.15 Files and tests

- `prototype/unit2d/`: `curves.py` (the curves and the regularisation), `mesh.py` (the families), `model.py` (residual,
  Jacobian, surface elimination, the ParFlow-like mode), `solver.py` (Newton, line search, fallback, steps, cost counters),
  `meters.py`, `case.py` (one run and its files, §9.17), `capped.py` (the cap), `readrule.py` (the rule's addition),
  `partR.py` (part R), `n_runs.py` (the read runs, §9.14 rulings 6 to 8), `verify/` (`v2_rest.py`, `v3_runs.sh`,
  `v3_compare.py`, `v4_sheet.py`, `v5_column.py`, `v6_saturated.py`, `identity.py`, `diag_undershoot.py`, `verify_all.sh`,
  `smoke_batch.sh`, `smoke_sweep.sh`), `tests/` (`test_curves.py`, `test_mesh.py`, `test_model.py`, `test_meters.py`,
  `test_solver.py`, `test_readrule.py`, `test_cap.py`, `test_case.py`, `test_nruns.py`, `test_verify.py`, `conftest.py`).
- Tests: 159 passed (`python -m pytest prototype/unit2d/tests`, about 30 s; the two capped-run tests take 10 s each).
- **`n_runs.py`:** N1 to N8 in the table's order; N9, N10 and N11 named from W. Before each launch: mains power, a clean tree
  (a failed git command is an error), and the budget with the running caps reserved (ruling 7); each run gets `--kind read`,
  so `case.py` itself refuses a dirty tree. Caps: 30 min; 55 min for N5's floor runs at F3 (ruling 4) and N8 at F3 (ruling
  6). N9 runs a case named twice (W = F3) once. N11 runs N1 to N8 at W whatever W is (N4 and N8 at F0 too), one at a time,
  and refuses to start while any other unit2d run or any parflow process is on the machine. The ledger
  (`~/parflow-runs/unit2d/N/ledger.jsonl`) gives each run's wall time, its cap, its registered cap and its outcome:
  completed, stalled, capped, stopped by the budget, or not run (budget). N9, N10 and N11 take one level or two (the
  registered level first, then W_tot under §9.19 S3); a run named at both runs once (`test_two_levels_run_each_case_once_registered_first`).
- Outputs: `~/parflow-runs/unit2d/verify/`, `verify2/`, `verify3/`, `verify4/` (the four verification passes),
  `~/parflow-runs/unit2d/smoke/` (smoke runs, never read for a gate), part R in `~/parflow-runs/unit2d/partR/`
  (information; reported in the record).

### 9.16 Fixes after Codex's read of the code (2026-12-18, before any read run)

Codex read all 29 files. It found no error in the residual, the Jacobian, the face rules, the surface form or the main
meters, and it reproduced four balances independently. The reviewer took all eleven of its findings. None of the fixes
changes a solution: three runs on the final code (`smoke/s13_identity/`: clay fed F0, loam two-storm F1, loam fed
ParFlow-like (1, 1)) are bit-identical to the same runs on the code before the fixes (`smoke/s12_identity/`) in every state
at the reading times, the last state, every step, every series column the two share and every reading and summary value
the two share. The one named exception is the applied run-on, the meter that A2 corrects (0 before, 150 L/m now)
(`verify/identity.py`; `identity.json` lists that difference, `identity_named_exclusion.json` passes with it named).

| Finding | The fix | Tests |
|---|---|---|
| A1 a capped run lost its evidence | every step row and series row is appended and flushed when it ends; the failed iterate is saved at each failed attempt; the checkpoint is written at the start, then at least every 60 s, also inside long solves and between failed attempts (the solver calls it at every Newton and fallback iteration); every `.npz` is replaced atomically (temporary file, then rename) | `test_cap.py`: `test_a_capped_run_keeps_its_evidence`, `test_a_capped_run_during_failed_attempts_keeps_the_failed_iterate` (a stop that cannot be reached: only failed attempts, killed at 10 s); `test_case.py`: `test_save_atomic_replaces_whole_files`, `test_a_run_writes_its_evidence_as_it_goes`; `test_solver.py`: `test_heartbeat_and_cost_counters` |
| A2 the applied run-on read 0 | the soil-side reconstruction and the gap (§9.8) | `test_meters.py`: `test_applied_run_on_from_the_soil_side` (in-house fed, unfed, UNIT-0; ParFlow-like fed), `test_applied_run_on_sees_a_missing_run_on` |
| A3 the budget did not count running runs | running caps reserved; caps cut to what is left; ledger labels (ruling 7, 8) | `test_nruns.py`: `test_budget_reserves_running_caps` (6 cases), `test_ledger_labels` (5) |
| A4 N9 at W = F3 | one run per case and change; N5's 55 min | `test_floors_at_F3_have_no_duplicates_and_N5_gets_55_min` |
| A5 N11's cases and its machine | N1 to N8 at W from the rows' cases; refuses a busy machine | `test_cost_cases_are_N1_to_N8_at_W_whatever_W_is`, `test_cost_runs_refuse_a_busy_machine` |
| A6 wall-in, base-in, series, extremes | §9.8 | `test_meters.py`: `test_exchange_parts_and_storage_series_are_kept` (fed, unfed), `test_admissibility_extremes_and_deep_pressure_change` |
| A7 switch and fallback tests | §9.2 | `test_model.py`: `test_interior_upwind_flip_one_sided_residual_and_jacobian` (8), `test_surface_exchange_flip_one_sided_residual_and_jacobian` (4); `test_solver.py`: the three fallback tests (§9.2) |
| A8 non-finite handling | §9.1 (reading (b)) | `test_model.py`: `test_surface_projection_raises_a_named_error_not_an_overflow` (3); `test_solver.py`: `test_a_non_finite_trial_point_is_rejected_and_logged`, `test_a_failed_attempt_names_its_non_finite_trial_points`, `test_fallback_non_finite_keeps_the_offending_candidate` |
| A9 clean tree and manifest | a failed git command is an error; the manifest lists every repository file the run imports plus `capped.py` and `pf_proc.py` (blob hash, tracked, dirty) and the whole tree's status; `--kind read` refuses anything but a clean tree; smoke, verify and test runs run and stay marked | `test_case.py`: `test_git_failure_is_an_error`, `test_manifest_covers_every_imported_repo_file`, `test_a_read_run_refuses_anything_but_a_clean_tree` (3); `test_nruns.py`: `test_git_failure_stops_the_driver` |
| A10 the verification gate | V3's comparison needs every registered metric on both sides and t95 reached on both or neither; every verification script exits non-zero on a false verdict and refuses to rewrite its JSON; `verify_all.sh` stops at the first failure | `test_verify.py`: `test_full_agreement_passes`, `test_both_not_reached_is_agreement`, `test_t95_reached_on_one_side_only_fails` (2), `test_a_missing_metric_fails` (2), `test_each_verification_script_exits_on_its_verdict` (5), `test_verify_all_stops_on_a_failure`, `test_identity_check_sees_equal_and_different_runs` |
| A11 numbers and timing | dkr/dp (§9.1), V3's largest difference (§9.9), V4 stated plainly (§9.10), the counters (§9.13, §9.17) | `test_heartbeat_and_cost_counters` |

### 9.17 What each run writes, and when (§2.2 item 11; after A1)

Each run writes into its own new folder (`case.py`; it refuses a folder that exists):

| File | When | What |
|---|---|---|
| `settings.json` | at the start | the case, the solver settings, the kind (read, smoke, verify, test), the checkpoint interval, the manifest (§9.16 A9) |
| `checkpoint.npz` | at the start, then at least every 60 s of wall time, checked at every Newton and fallback iteration and after every attempt; replaced atomically | the last accepted state, its time, the checkpoint's number and the wall time |
| `steps.csv` | one row when each accepted step or failed attempt ends, flushed | time, length, outcome, iterations, reason, block of the largest residual, landing, norm, the fallback's use, the non-finite trial points |
| `series.jsonl` | one row when each step is accepted, flushed | §9.8's series |
| `failed_iterate.npz` | at each failed attempt; replaced atomically (the last one stays) | the failed iterate, its time, its step and its reason |
| `nonfinite_candidate.npz` | when the first non-finite trial point of the run occurs (checked at every iteration) | that state, its time, step, λ and message |
| `state_<phase>.npz` | at each reading time; atomically | the state |
| `last_accepted.npz`, `series.npz`, `summary.json` | at the end | the last state; the series; the readings, balances, run-on gap, admissibility, deep pressure change, steps and failures by reason, fallback and non-finite counts, the cost counters and the wall time |
| `cap.json` (by `capped.py`) | when the process ends or is killed | the cap, the wall time from process start to exit, whether it was capped, any process left |

A run killed by its cap therefore keeps its settings, every step up to the kill, its series, a checkpoint at most 60 s
old, and its last failed iterate.

### 9.18 Deviations and lapses

- **Part R ran before the reviewer's acceptance.** The registration (§6 rule 1) allows part R at any time when N11 is not
  timing; the reviewer's hand-over said no part R run before acceptance. Its nine ParFlow runs ran one at a time on
  2026-12-18 from 16:07:43 to 16:25:47 (1,083 s). **Other runs were going at the same time:** the in-house smoke batch `s7`
  (from `s7_loam_fed_G0` at 16:07:43 to `s7_clay_fed_F3` ending 16:24:13) and `s8_clay_unfed_F1` (16:25:02 to 16:25:12), one
  at a time, so one in-house smoke run shared the machine with each ParFlow run. ParFlow 3.15.0 is unchanged and its values
  do not depend on the machine's load, so the runs stand as information. Their wall times, and the `s7` smoke timings (among
  them loam fed F3, 413 s, in §9.13), were measured on a shared machine.
- **V5's first form was overwritten** (§9.9): its four numbers come from its printed output; the record gives them.
- **Tests after code, twice:** `n_runs.py`'s first test was written after the driver, and `verify/identity.py`'s test
  after the script. The other fixes were written test first.
- **The first form's figures corrected here:** the dkr/dp bound (§9.1), V3's largest difference (§9.9), the timing shares
  (§9.13).

### 9.19 The reviewer's supplement (2026-12-18)

**Declared after sweep2's readings were seen by the reviewer, before any read run. It changes no gate and no outcome.**

The reviewer's reason, in short: after the builder's correction on the deep cells (§9.9), the reviewer read sweep2's
smoke readings (both soils, F0 to F3, G0 to G2) to judge whether the coarse deep cells call for a different F0. They do not:
clay's gated quantities barely move from F0 to F3 (clay fed C 128.35 to 129.19 L/m, Q 282.05 to 282.40 L/m), so F0 and G0
stay as they are. The reviewer also saw that in loam unfed C falls 128.15, 126.80, 125.15 L/m, while bin 6 (14.86, 17.07,
19.10) and Xin (25.05, 28.95, 31.57) rise by a near-constant amount per halving: the pattern of the corner caution (§9.12).
Q, C + I, F and gross X out move little. If the read runs repeat that, G1 fails for loam on the split (N2's C, perhaps net X
and I), and by the registered table the outcome is row 3, "Fail". G1, W and the outcome table are not changed: they were
fixed before these values were seen, and the trial is read by them as written.

- **S1. The totals set.** A second reading, reported beside G1 under its own name: the registered rule applied to C + I, Q,
  F, gross X out, t95, ψ_b max and S_f max (N1, N2, N5, N6), and to I and Q (N3, N7). W_tot is the coarsest F level that
  qualifies for all of them in both soils; W_tot,loam and W_tot,clay likewise.
- **S2. The corner reading.** For N1, N2, N5 and N6: bin 6, Xin, C and net X per level on F and G, the change per halving,
  and whether those changes shrink (ratio under 0.7), hold (0.7 to 1.3) or grow. Reported; no gate.
- **S3. Runs at W_tot.** If the registered rule yields no W for a soil, N9, N10 and N11 run at F2 for it as registered, and in
  addition at W_tot if that differs from F2 and exists. G1b's and G2's comparisons are reported at W_tot as well. These
  extra runs come from the same budgets and the same reserve; if the reserve runs short, the registered runs go first
  (`n_runs.py` takes the two levels in that order).
- **S4. The record** states the registered outcome by the registered table first, then the totals-set reading, labelled as
  a supplement declared after smoke values were seen. Which of the two matters for the design tool is Arik's decision, not
  the record's.

The executing session reports to the reviewer when N1 to N8 are done, with W by the registered rule and W_tot, before N9
starts, so that the reviewer can check the naming of W from the runs.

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
