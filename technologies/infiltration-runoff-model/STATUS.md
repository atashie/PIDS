# Infiltration-runoff model: status

**Written:** 2026-12-14 by the reviewer session (Claude), at commit `da92121`.
**Sources:** the plan's execution log (`docs/plans/2026-09-23-represented-network-plan.md` §12), the records in
`validation/sanity/`, and an independent Codex audit of 2026-12-14 (`reviews/strategic/2026-12-14_codex_strategic_review.md`).
No simulation was rerun for this page. Update it when a rung changes state; do not append history here.

## 1. The goal

A physics-based model of surface and subsurface flow (saturated and unsaturated) with variable resolution in space and time.
It must compute catchment processes (ponding, infiltration, percolation, water-table change, surface and subsurface drainage)
together with PIDS features that pass water at rates orders of magnitude above or below the soil.
First deliverable (Arik, 2026-12-14): **a design tool**, fast and robust enough for design sweeps across soils and storms.

## 2. The current line

**Retired in its present form on 2026-12-17 (§5 item 2); kept frozen.** A 1-D feature network (`network/pids_network`) coupled through an iterated, chunked-restart sidecar to a coarse ParFlow host
(`parflow/cases`). Plan: `docs/plans/2026-09-23-represented-network-plan.md` (rev. 3, with later amendments).
Current experimental configuration: **G4** (`parflow/cases/w4b3e.py`), built on G2r and G3. No configuration is validated for production.

## 3. Validation ladder (plan §5)

| Rung | What it tests | State | Record | Caveat |
|---|---|---|---|---|
| G0 | Host surface partition, no features, 1 m and 0.25 m | passed (amended scope) | `validation/sanity/G0_host_skin_gate__2026-09-23.md` | Says nothing about feature coupling |
| V1a | Network alone, flat open channel | passed (+6 %) | `validation/sanity/W1_network_module__2026-09-23.md` §6 | Intake prescribed from the reference |
| V1b | Network alone, blocked outlet | passed (ratio) | same | Absolute blocked delivery about 4x the reference |
| V1c | Network alone, conductivity ladder | **failed** (weakest rung -21 %) | same; `network/tests/test_v1_rungs.py` (strict xfail) | Three of four rungs pass |
| V7 | Wall-exchange sub-model alone, dry clay | passed | `validation/sanity/W2_wall_exchange_V7__2026-09-23.md` | Standalone only |
| V2 | Coupled, clay trench, storage identity | **failed** | `validation/sanity/W4b_coupled_ladder__2026-09-28.md` §4 | No later sign-off |
| V2b | Coupled, loam trench, arrest | original failed; a scoped replacement passed | `docs/plans/2026-10-04-scoped-baseline-M23-M26.md` | End-of-event total only; exchange pathways and transients are wrong |
| V3 | Coupled, toe drop, clay | delivery passed; plateau **failed** (0.006 against 0.74) | `validation/sanity/W4b_coupled_ladder__2026-09-28.md` §6 | The reference plateau is capillary retention, which the vessel does not hold |
| V4 | Coupled, drywell, clay and loam, dry and wet | **not scored** (screen fails) | `validation/sanity/W4b-3e_capture_budget__2026-12-13.md` §0 | October coupler (flagged chunks accepted): dry clay completed, R +2.4 %, but failed its run gate (`W4b-2_transfer_V8_N_V4__2026-10-05.md` §3.1). G4 (stops on flags): stops at 0.437 d of 0.9 d |
| V5 | Coupled, natural daylight return | not run | `docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md` §6 | Return path not built |
| V8 | Coupled, two storms | **failed** (October); **not scored** (December screen fails) | `validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md` §0; `W4b-3e` §0 | October: completed; ratio inside, vessel 0.956 against ≥ 0.98. G4: stopped by the disk guard at 0.685 d of 1.1 d, with 169 flagged chunks |
| W5 | Dense against sparse; acre demonstration | comparison not readable; demonstration not run | `validation/sanity/W5-i_dense_vs_sparse__2026-10-05.md` | |

Passed outright: G0, V1a, V1b, V7. All four are standalone or featureless. **No coupled rung has passed as registered.**

## 4. Measured cost of the current line

- Coupled wall time on the 3 m x 4 m validation box (host 0.25 m): 21 to 26 s per chunk (`W4b-3_transfer_rungs__2026-12-01.md` §3).
  Those figures are G2r's. At G4 the dry-clay run took about 60 s per committed chunk: 11,280 s of run wall time (`W4b3e_A3.json` `wall_s`; 11,712 s
  with the launch, `W4b-3e_capture_budget__2026-12-13.md` §1) for 190 chunks to 0.437 d, where it stopped.
- Featureless host at a quarter acre, 0.25 m: 0.8 to 7.1 h per event on 4 ranks (G0 record §7). Coupled cost at that scale is not measured.
- Archive volume: 67 GiB for one package (W4b-3e); 123 GiB of older run files were deleted on 2026-12-13 to free the disk.

## 5. Decisions and what is open

1. **Decided (Arik, 2026-12-14):** the restart-sidecar line was frozen and four approaches were compared.
   Final record: `validation/sanity/architecture_comparison__2026-12-17.md`.
2. **Decided (Arik, 2026-12-17):** the restart-sidecar line is retired in its present form (two stop rules hold); this may
   be reassessed. The one-system prototype was closed at C1. No move to a monolithic solver or to ATS now.
3. **Decided (Arik, 2026-12-17):** the run-time budget for the design tool is **36 hours per storm and site**.
   No coupled cost at a quarter acre has been measured against it.
4. **Next step (Arik, 2026-12-17):** the unit-cell test at patent spacing, resolved in ParFlow.
   Registration: `docs/plans/2026-12-17-unit-cell-test-registration.md`. It builds no closure and chooses no architecture.
   Record: `validation/sanity/unitcell_test__2026-12-18.md` (2026-12-18): the mesh gate fails at half cell size, so every
   reading is an indication only; the units repeat (Q1); of the two registered storage laws, the equilibrium-profile law fits
   within 10 % and arm A's linear law does not (Q2); 4 of the 12 read runs stalled, all in clay.
   Unit-cascade test (Arik, 2026-12-18): `validation/sanity/unitcascade_test__2026-12-18.md`. The strip is reproduced by a
   chain of closed units joined only by passed-on surface water, in every case run (loam long, short and two-storm, clay
   short, loam long at half size); a predicted pass on a level 2-D subsurface, not a field result.
   Single-unit mesh and stall test (Arik, 2026-12-18): `validation/sanity/unitmesh_test__2026-12-18.md`. Clay stalls are
   rescued only by a setting with a relative-permeability table (K2), not at the finest fed levels; with run-on the unit's
   total intake is inside 2 % at the registered mesh and its split is not converged; unfed, and without a channel, the
   outflow is not mesh-converged in loam.
   In-house unit solver trial (Arik, 2026-12-18): `validation/sanity/unit2d_trial__2026-12-18.md`. Registered outcome Fail:
   G1 names no working mesh in either soil (the channel/soil split does not settle; it leaves its mark only in loam unfed);
   at F2 clay also fails G4 (one quantity, by 0.02 L/m) and G5. The totals (C + I, Q, the fill's intake F) settle by F1,
   pass G2 against ParFlow there, and a long storm runs in under 30 s at F1 (two-storm clay 73 s); the path check G1b fails
   by the rule on three totals whose series stay within 0.2 L/m. Every clay run completed. Which reading matters is Arik's
   decision.
5. **Decided (Arik, 2026-12-19):** the design tool may rest on the unit's totals (the fill's total intake F, C + I, Q, gross
   X out, the drain time, the heads); the split of the intake between the channel's top and the soil beside it is not
   required. The in-house solver (`prototype/unit2d`) at F1 is the candidate for the unit, with the limits of
   `validation/sanity/unit2d_trial__2026-12-18.md` §1 and §11 (not a clean pass: G4 at the finer level, G1b on three
   totals). No next step is named yet.
   Chain test (registration 48e5bd2; record `validation/sanity/unitchain_test__2026-12-19.md`): registered outcome Not
   established — loam: mesh or step dependence not excluded (H3 fails on 23 of 105 readings, each change within its mark; a
   capped F3 diagnosis shows the change shrinking on the 16 readings it reached); clay: Incomplete as registered, because the
   two-storm strip took 3,420 s against a 3,300 s cap; under Arik's amendment of 2026-12-19 (2 h cap, set before the run) clay
   reads Pass and the overall Clay only. In all four cases the chain of nine units reproduces the F1 strip within the marks. No
   next step is named yet.
   Loam mesh study (registration 0aebcd9; record validation/sanity/unitchain_loam_mesh__2026-12-19.md): outcome "F1 not
   within the mark of F3" — the fill time t95 of units 2–9 moves 0.0054 d from F1 to F3 against a 0.005 d mark, and its
   one-ratio estimate leaves the mark for units 1–9. The other 96 of 105 readings (every volume, fill-state reading, outlet
   time and the peak) are within the mark at F1 and pass the estimate gate: 59 by the ratio (largest (D + r)/mark 0.80, the
   outlet's t10; volumes at most 0.62), 37 because the last change is under a tenth of the mark. It changes no outcome of
   the chain test. No next step is named yet.
   Sloped subsurface, chain against strip (registration 68de303 with amendment 1, 902b349; record
   `validation/sanity/unitchain_slope__2026-12-23.md`): as first registered, Verification failed — two balance and
   relaxation tolerances of the verification were missed, and no cell has an outcome. Under amendment 1 (the two
   tolerances loosened after the values were seen, approved by Arik on 2026-12-21; the reading that the misses are the
   solver's stopping tolerance is not tested) the outcomes are: loam 2 % Pass (long and two-storm; no mesh or step screen
   at 2 %); clay 2 % not Pass (long storm: every reading within its mark, the tail screen missed at 0.251 and 0.254 against
   0.25 at unit 9; two-storm: one reading at 1.2 marks at unit 9); loam 10 % Chain fails (passed-on water of units 1–6, up
   to 2.2 marks); clay 10 % Chain fails (seven readings, up to 3.5 marks at units 8–9; the chain also over the cost limit,
   655 s against 600 s). The 10 % mesh and step screens pass. The clay strips' net upslope subsurface flow (10 % long,
   2 % two-storm) is not explained.
   Two supplements (registration a6e9f80; record
   `validation/sanity/unitchain_slope_supplements__2026-12-23.md`) change no outcome above. Stopping tolerance (the six
   verification runs repeated at 1e-9 and 1e-10): Partly supported — the balance errors and the relaxation range fall
   with the stop in every run, to 5e-6–0.013 (balance) and 0.010–0.015 (range) of their 1e-8 values at 1e-10; the clay
   mirror's balance at 1e-9 fell to 0.44 where the rule asks a third; at 1e-10 the relaxation runs still miss the
   first-registered 1e-6 L/m; the loam relaxation at 1e-10 cost 1,293 s against 11 s. The clay strips' saved states
   (description only, same code for flow and potential): the strips' mean base table had moved at most 0.055 m at the
   storm endpoints (the chains' 0.068 m) and rose up to 2.0–2.2 m at the downslope units by the event's end (the
   chains' 2.1–2.3 m); of the 13 plane-intervals with net upslope flow in the strips, four (clay 10 %, planes 5–8,
   recession) have the lowest cells' potential higher downslope at both ends, six (clay 2 % two-storm, planes 3–8) at
   the end only, three show no drop. The cause is not established.
   The strip as the design tool, first qualification (Arik, 2026-12-23: "Strip as the design tool first", ahead of
   two-way coupling in the chain; registration d4df945, build f9dc404; record
   `validation/sanity/strip_tool_qualification__2026-12-25.md`): loam (F2) and clay (F1) both **Qualified for the
   first version**. That means, for the long storm, this start recipe and this geometry only: the strip completes with
   its balances and readings at 9 and 18 units at 10 % and at 36 units at 2 % and 10 %, each 36-unit run under 8
   hours; and at nine units and 10 % the gated readings are within the marks across one mesh level (largest e 0.78
   loam, 0.31 clay, both on t95) and within a quarter of the marks with the largest step halved (0.080 and 0.005). The
   mesh screen has two levels and shows no trend; the step screen is weak for clay and does not exclude time-step
   dependence; no 36-unit run has a mesh or step comparator. Cost: loam 36 units 1.1–1.2 h, clay 5.8–7.0 h per run (B4
   and B6 ran over 1.5 times the table's projection on Arik's approval); 107,057 s of the 144,000 s budget, with the
   two reruns. Descriptive parts, no outcome word: the outlet's share of the rain falls with length (14.7 % to 12.5 %
   loam, 46.1 % to 43.1 % clay, 9 to 36 units at 10 %; the start differs with length, so nine units do not scale by
   multiplication); an open downslope end (a fixed-pressure reservoir, not a seepage face) changes the last unit
   (loam) or last two (clay) by more than a mark at 9 and at 36 units, lowers the outlet outflow by 73 L/m (loam) and
   42–43 L/m (clay) and raises the total export by 34 and 49–51 L/m; with the fills the outlet outflow is lower than
   in the control without them by 31.6 % of the rain (loam) and 23.2 % (clay) at 10 %, and by 31.9 % and 23.5 % at 2 %
   (the 2 % comparison is supplemental, from reruns chosen after the results; a fault of the registration), with the
   same amount more in subsurface storage at 0.9 d, which is not shown to be permanent retention; a start table 0.20 m
   lower changes the outflow with fills by 10 and 16 L/m. Not shown: other storms, starts, slopes or lengths; any
   check against another code or field data.
   Loam's working mesh is F2 and clay's F1 (Arik, 2026-12-21). No next step is named yet.
   ATS check of the sloped strip, step 1 (Arik, 2026-12-26: "Proceed with step 1"; registration c671c95; record
   `validation/sanity/ats_strip_check__2026-12-27.md`): nine units at 10 %, long storm, with and without fills, ATS
   against the in-house strip. Loam **Agrees within 2 % of rain**: the fills change the outlet outflow by -830.4 L in
   ATS and -852.3 L in-house per metre of width, and the strict mark is missed by 4.8 L. ATS checked on two meshes
   (F0, F1) and, on F0 only, at a tighter nonlinear tolerance. ATS result sensitive to mesh or tolerance. Clay
   **Agrees within the mark** (-621.6 against -627.4 L). No ATS mesh or tolerance check for clay. No ATS run with the
   in-house face rule for clay. Single runs agree less well: ATS gives 21 to 51 L less outflow than the in-house
   model, and the cause is not found. In loam, ATS with the arithmetic-mean face rule gives -838.8 L, which is 8.4 L
   more negative than with its upstream rule. Post hoc: those two runs have an unexplained outflow pulse at the start,
   so their single-run outflow, peak and t10 do not stand for the in-house rule. The record does not attribute the gap
   between the codes to the face rule, and does not rule it out. Full companion figures are in the record. Agreement
   of two codes with the same equations, parameters and mesh is not field validation.
   Rung 2, loam, one sloped unit in both codes (Arik, 2026-12-27: "Run the comparison first"; supplement
   `validation/sanity/ats_strip_rung2__2026-12-27.md`): against in-house F1, ATS gives 3.5 L (fills) and 4.7 L
   (control) less outflow per metre of width (3.8 and 5.6 L against F2), about one ninth of the nine-unit gaps: a gap
   of about the strip's per-unit size occurs without run-on. The difference that makes it is not found. ATS ran one
   mesh. One in-house gate was re-read after the runs (supplement §4). Rung 1 is not run.
   The design tool, step 2 (Arik, 2026-12-27: "Proceed as recommended"; f236044, `prototype/design_tool/`): one case in,
   the strip with and without fills, one report. Its level line says when a case is outside the qualified range. The
   soil, slope, length and design storms of a real or typical site are not given yet.
   Control screen (registration 7b25a01; record `validation/sanity/strip_control_screen__2026-12-28.md`): the strip
   without fills, loam and clay, both **Control screened at nine units** (10 %, long storm: every reading within its
   mark across one mesh level and within a quarter of it with the largest step halved; largest e 0.79 loam and 0.24
   clay, both on t10). No change to the K0-K5 statement. Not a check against another code or field data.
6. **Full-model plan, package 1 (channels only, approved by Arik on 2026-12-29, at most 80 run hours).** Plan:
   `docs/plans/2026-12-29-three-level-plan.md`. Step A, head-driven surface flow in the 2-D solver (record
   `validation/sanity/package1_step_a__2026-12-29.md`): **Step A passed**, by the corrected reader. The reader as
   committed before the runs reads Not established. On the nine-unit strip at 10 %, the new law changes no volume by
   more than 0.02 L per metre against the kinematic law. No mesh or step study of the strip with the new law. No result
   applies to the new sand.
   Step B, the new sand in one 2-D unit (records `validation/sanity/package1_step_b__2026-12-29.md` and
   `package1_step_b_round2__2026-12-30.md`). **Loam at 10 %, loam level and clay at 10 % pass step B at F1.** Volumes,
   rates and times hold for half the step and for a finer mesh. In round 1 no branch passed: three
   read Not established and level clay read Fails at F1, all on point pressure heads.
   After those results Arik made heads reported, not required, "for now" (2026-12-30, addition 1). Point heads near a
   wetting front are not settled at F1: up to 108 mm at a probe, and up to 544 mm elsewhere in the section (post hoc).
   Clay level stays stopped until Arik reopens it. Step C can start for the three branches, with its own registration.
   71 of 190 starts and 1.38 of 80 run hours are used.
7. Open: the full repository restructure (strategic review §7); what in `~/parflow-runs` must be kept. (`main` was pushed at Arik's request on 2026-12-19 at a917594, on 2026-12-21 at 4d15e43 and on 2026-12-23 at 30f3421.)

## 6. Where things are

| Path | Content |
|---|---|
| `docs/plans/` | Plans and pre-registrations, one file per package, dated |
| `docs/strategy/` | Strategic reviews and the package index |
| `validation/sanity/` | Records (results) and, for now, the per-package review files |
| `validation/sanity/reference_series/` | Reference time series from the resolved runs (the validation set) |
| `network/` | The feature network, wall exchange, coupler (Python package `pids_network`, with tests) |
| `parflow/cases/` | ParFlow decks, per-package drivers (`w4b*.py`), their tests. Later drivers import earlier ones: none is dead code |
| `forward-model/` | The retired in-house DOLFINx engine (June 2026). Its closures were ported to `network/` |
| `benchmarks/` | June 2026 comparisons of the in-house engine against ParFlow |
| `~/parflow-runs/` (outside the repository) | Run archives. Drivers bind to these by absolute path and content hash |
