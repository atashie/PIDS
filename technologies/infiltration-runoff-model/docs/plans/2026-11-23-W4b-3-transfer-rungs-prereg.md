# W4b-3 pre-registration — the transfer rungs V8 and V4 on the adopted coarse configuration (a screen first)

**Date:** 2026-11-23, registered before any build or run.

**Decision.** Arik, 2026-11-22: "Adopt G2, return to V4/V8", then "One package, screen first". W4b-2g closed with G2's configuration
as the coarse-run default (record `validation/sanity/W4b-2g_pond_wait__2026-11-22.md` §13). The approved climb (plan §12, 2026-10-02)
is V4 / V8 and, in parallel, the sparse-mode closure and W5's quarter-acre dense-vs-sparse comparison. Its loam physics step is done
(W4b-1f). This package is V4 and V8. The sparse track is a separate package after it (one machine runs one package at a time).

**Parents.**
- W4b-2 (`docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md`; record `validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md`,
  review integrated in its §9): the V8 and V4 constructions, meters and criteria. W4b-2 did not pass: V8 failed (S_eq, the blocked
  gain); V4 was not readable (G-run on every run; the dry-loam runs stopped on cost).
- W4b-2g (record above): the adopted configuration and its known limits; record §11's carry-forward list.
- The W4b prereg (`docs/plans/2026-09-28-W4b-coupled-ladder-prereg.md`) §4: the V8 and V4 criteria and predictions.

**Status:** DRAFT FOR REVIEW when committed (`1d84cb1`). **Amended 2026-11-23** on Codex's prereg review (§11; "Amend before building"); where §11 and the text above differ, §11 governs. **Amended again 2026-11-23** on Codex's second prereg review (§12; "Amend again before building"); where §12 and §11 differ, §12 governs. The order: this registration, a Codex prereg review, the amendments, Arik's call, the
build (tests first), stage A, stage A's reading, stage B (only where §4 allows it), the readings, the record, Codex's landed review,
Arik's call. **Built** 2026-11-30 (§13). **Deviation §14-1** 2026-12-01 (Arik's "Repair, fresh attempt": attempt 1 stopped at A2 on my M40
reader defect; attempt 2 in `~/parflow-runs/w4b3_a2/`). **Deviation §14-2** 2026-12-01 (Arik's "Post hoc repair": three reader defects of
mine in SA and E). **LANDED** 2026-12-01: record `validation/sanity/W4b-3_transfer_rungs__2026-12-01.md` -- V8 and V4 "not run
(screen)" (A1 host abort before t_fill; A2 and A3 stopped on flags; A4 passes); registered A0 "fail" (my readers), post hoc A0 "pass"
(A0a = G2 bit for bit); 8 of 10 references stand at 1e-7, the two wet-clay chains incomplete; no stage B run. Codex's landed review integrated 2026-12-01 (record §11: "Accept with corrections"; P4 is a hit -- A1 flagged before its host abort).
**CLOSED** 2026-12-01 (record §12, Arik's "Flag diagnostic").

## 0. Facts at registration (each read from its source on 2026-11-23)

### 0.1 The adopted configuration (G2) and where it is qualified

- **G2** (`~/parflow-runs/w4b2g/W4b2g_G2.json`): M47 (`native_handoff="same"`) with M49 refresh at two pieces (`drain_pieces=2`,
  `drain_mode="refresh"`, `restart_split=2`). The feedback loop is `max_iter` 8, `tol_p` 2e-4 m, Aitken from ω0 0.5, on_limit
  "flag", `host=True`. The host tolerance factor is 0.001, `capacity_law="axial"`, `mapping="layers"`, `elevation=True`,
  `min_chunk_frac` 0.5, the lumped contact with `water_limited` (M32), `correction_wall="capped"` (M34) and
  `contact_override="area"` (M36). The inner controls are `host_max_step_frac` 1/32, `submodel_dt_frac` 1/128 and
  `network_substeps` 40, as per-chunk M44 controls on C_id's schedule.
- **Its schedule is archived, not generated.** C_id's 80 chunks are W4b-2c's K_fo schedule cut at t_b = 0.374982 d
  (`w4b2q.k_schedule`). K_fo's lengths came from the ladder's adaptive rule: a nominal 5 min while raining and 30 min dry
  (`w4b_ladder.py:35`), the cap 0.3 d_s / (1.05 q_max), snapping to the rain switches and the extra endpoints, and the
  `min_chunk_frac` remainder split. Two chunks (62 and 68) are halvings that K's `on_limit="halve"` made. No function generates
  such a schedule for another storm.
- **Where it is qualified:** the FO window only. That is W4b-2's V4 free-outlet construction for loam from a dry start
  (`v4_kw("loam", "dry", "rc_fo", "L1")`), with rain 0.5 m/d on [0, 0.249984) d, to t_b. No run of the adopted configuration
  exists on the RC construction (the drywell), on clay, from a wet start, on the pad, or after 0.375 d.
- **Its known limits** (W4b-2g record §13): on the median, G2 is within 0.5 % of D80's distance from D160. The tail is up to
  2.61 b on OBS and 12.17 b on the dense kinds, largest at the chunk-73 dry-out. The adoption rests on W4b-2g's post hoc row.
- **Its cost:** 1,398 s for 80 chunks, 17.5 s per chunk (639 native runs). The mean is 3.86 iterates per chunk, at most 5.

### 0.2 W4b-2's V8 and V4 (the constructions, meters and criteria reused here)

- **V8** (W4b-2 prereg §0.2, §2.2): the clay 48 × 24 × 16 pad boxes, hydrostatic start with the water table at 0.35 m; rain
  0.5 m/d on [0, 0.3) and [0.5, 0.8) d, to 1.1 d. The open trench sb1 (with a daylight FreeOutfall) and the amputated sb3
  (Blocked). References `reference_series/bp1_2s_open.npz` and `bp1_2s_amp.npz`. The criteria (W4b-2 §3.2): the open CQ ratio
  in [1.07, 1.37] (reference 1.2225) and S_eq(0.50) ≥ 0.98 (reference 0.9870); the blocked storm-2 gain ≤ 0.05 (reference
  0.0166).
- **V4** (W4b-2 prereg §0.3, §2.4): the RC box 3 × 4 × 3 m, tilted-V, closed subsurface, uniform ψ −150 m (dry) or −3.3 m (wet),
  clay and loam, the storm 0.5 m/d × 0.6 d then 0.3 d dry. The channel (D 0.3125 m) and the drywell (M5, 43 slices). The control
  is the free-outlet construction (FO). R is the soil-only recharge at t_end. The criteria: R_RC > R_FO in all four cases; clay
  R(dry) > R(wet); loam |R(dry) − R(wet)| / R(wet) < 0.05. References: `coupled_recharge_dry_wet__2026-07-08.md`.
- **W4b-2's results** (its record and §9): V8 failed on S_eq (0.9564 / 0.9563) and the blocked gain (0.0562 / 0.0560), with the
  ratio passing (1.2728 / 1.2692). V4 was not readable: every run failed G-run (the host books on the 3 m boxes; the relative
  closure clause on the empty drywell slices, later found to be a meter defect, W4b-2n A). The dry-loam V4 runs were stopped on
  cost: 24 host runs per chunk under FEEDBACK_1D's halving, about 19 h projected.
- **W4b-2's costs per chunk** (its archive): RC clay dry 16.0 s (229 chunks), RC loam wet 13.1 s, FO clay dry 7.0 s, FO loam wet
  5.3 s, V8 open 2.37 s (284 chunks). Those ran with host tolerance ×1 and no host step cap.

### 0.3 The references' own state (read from their records, not qualified here yet)

- **V8:** books −0.42 % (open) and −0.08 % (blocked) of the 4.32 m³ of rain, that is about 18 L and 3.5 L (W4b-2 prereg §0.2).
  The CQ and the vessel are direct meters (the y-face Darcy flux, θ over the fill box), not the books.
- **V4:** R from θ over the soil at t_end (`feature_analysis.soil_recharge`), at DX 0.0625.
- None of these references has a tolerance pair or a spatial-convergence result. The plan (§12, 2026-10-15) asks for a qualified
  reference with success criteria declared first; only the FO window's R4 is qualified (W4b-2q).

### 0.4 The code at registration (what blocks a direct rerun)

- M47 refuses `on_limit="halve"` (`coupler.py:466-467`); FEEDBACK_1D halves. `schedule=` also refuses halving.
- `chunk_controls` (M44) needs `schedule=` (`w4b_ladder.py:1190-1191`). The M41′ form of the same controls
  (`host_max_step_frac`, `submodel_dt_frac`, `network_substeps`) runs on the adaptive rule.
- `final_checkpoint` (M39, needed by M47's books reader) refuses `top_cells` (`w4b_ladder.py:1192-1193`); V8's meters use
  `top_cells` (`w4b2.py:192-193`).
- `pair`'s matched featureless control receives only the times, the IC, the rain schedule and the host tolerance factor
  (`w4b_ladder.py:1401-1403`). It cannot match G2's host settings (the host step cap, the restart split).
- W4b-2u's, W4b-2l's and W4b-2p's readers are fixed to the FO network (19 rows, 18 links, 80 parents). RC has 21 segments with
  the drywell; sb1 has 21.
- No test runs a drywell under M47 or M49. No refusal is specific to the drywell; M36 does not act on the drywell's contact.

## 1. Questions

- **Q-A (the screen).** Does the adopted configuration, in a form that runs on other storms (§2.1), (a) reproduce G2 on the
  qualified window within G2's own known tail, and (b) run the V8 pad and the V4 RC and FO boxes cleanly: no flag, the corrected
  construction gates, the M47 books and the M49 piece law, at a known cost? Are the V8 and V4 references stable under a tighter
  solver tolerance?
- **Q-V8 (stage B).** On that configuration, does the represented clay pad reproduce two-storm re-wetting: the storm-2 / storm-1
  CQ ratio and the vessel in the gap (open), and the blocked trench's storm-2 gain?
- **Q-V4 (stage B).** With the drywell (M5), does it reproduce the references' recharge orderings: R_RC > R_FO in all four cases,
  clay R(dry) > R(wet), loam R(dry) ≈ R(wet)?

## 2. Construction (fixed here; every value from the construction or an archive, none fitted)

### 2.1 The configuration in rule form ("G2r")

G2r is G2 (§0.1) with two changes, both forced by §0.4. Every other setting is G2's.

1. **The chunk length comes from the ladder's adaptive rule, not from K_fo's archive.** The nominal chunk is 5 min while raining
   and 30 min dry, × refine. The cap is 0.3 d_s / (1.05 q_max). Every rain switch and every reading time of §2.3 and §2.4 is a
   chunk boundary. The `min_chunk_frac` 0.5 remainder split stays. There is no halving: on_limit is "flag", as in G2.
2. **The inner controls are fractions of each chunk** (the M41′ form): `host_max_step_frac` 1/32, `submodel_dt_frac` 1/128 and
   `network_substeps` 40, with G2's carried-step rule (its `carries` record). On C_id's schedule this gives G2's M44 controls
   (§5, test T1).

The run stops after 3 flagged chunks (`stop_flagged` 3, as G2). A stopped run fails the screen.

### 2.2 The matched featureless controls

Every coupled run has a featureless control on the coupled run's archived chunk times, with the same IC and rain and the same host
settings: the tolerance factor 0.001, the host step cap of 1/32 of each chunk, the restart split at the same piece boundaries and the
same carried-step rule. The schedule identity is checked (W4b-2's G-run clause). This needs an extension of `pair` (§5, T3).

### 2.3 V8 (clay, the pad)

W4b-2 §2.2 exactly: the hosts (`box("pad", "clay", 0.25, sumps=True, velocities=True)` with M23 and M26 (a)), the sb1 and sb3
networks with M26 (b), the rain, the reading times 0.3, 0.5, 0.8 and 1.0 d, and the meters (CQ through the y = 4.2 plane, V_tot =
V_net + ΔS_top, S_eq, the gain). One change: ΔS_top is computed from the chunk-boundary checkpoints with `w.top_storage`, not from
the `top_cells` hook, because M39's terminal checkpoint refuses that hook (§5, T4).

### 2.4 V4 (the RC box with M5, and the FO control)

W4b-2 §2.4 exactly, with its deviations 1 (the junction's area capped) and 2 (a full drywell's wall head is the channel's level):
the RC host with the depth-limited seal, the channel and the drywell segment with its 43 slices and the junction, the FO control
construction, the meter R (the host's storage change over the soil cells), the cases {clay, loam} × {dry, wet}, the ref storm
(0.5 m/d × 0.6 d, then 0.3 d), and t_end 0.9 d. The long storm is not run.

## 3. Stage A, the screen

### 3.1 The arms

| arm | case | storm and end | level | compared with |
|---|---|---|---|---|
| **A0** | the FO window (FO, loam, dry), G2r | the FO window's rain and reading times, to t_b = 0.374982 d | L1 | G2 (archived) |
| **A1** | V8 open (sb1), clay pad, G2r, with its matched control | V8's, to 1.1 d | L1 | the screen gates |
| **A2** | V4 RC, loam, dry, G2r, with its matched control | the ref storm, to 0.9 d | L1 | the screen gates |
| **A3** | V4 RC, clay, dry, G2r, with its matched control | the ref storm, to 0.9 d | L1 | the screen gates |
| **A4** | V4 FO, loam, dry, G2r, with its matched control | the ref storm, to 0.9 d | L1 | the screen gates |
| **A-R** | the 10 references the readings use, rerun at a 10× tighter nonlinear tolerance | their own | their own | the archived references |

A1–A4 are also stage B's L1 runs of their cases (§4): they are not run again.

The screen covers the four construction families: the clay pad, RC with loam, RC with clay, and FO with loam. A1 (open) is the harder
of V8's two networks (the daylight outfall). Loam from a dry start is the case that stopped W4b-2 on cost, and clay is the soil that
flagged on the loop before (W4b-1d R-E).

### 3.2 A0: the rule form on the qualified window

- **A0's gates:** W4b-2g's I1 as read by its post hoc E2: W4b-2d's D4 manifest with A5′ (carry-aware) and Z4′, and the piece checks
  as fixed on Codex's landed review (W4b-2g record §12).
- **A0's reading:** max |A0 − G2| / b and the count above b, on the OBS population and each dense kind, through W4b-2g's
  carry-aware parts and W4b-2u's comparison. The schedule difference is reported: the chunk count and every chunk whose length
  differs from C_id's.
- **A0 passes** when its gates pass and its maxima are within G2's own distance from D160: **2.61 b on OBS and 12.17 b on every dense
  kind** (W4b-2g record §5). Then the rule form's departure from G2 is no larger than the adopted configuration's known
  uncertainty, and G2r stands for G2 on other storms.

### 3.3 The screen gates (A1–A4, and every stage B run)

- **S1, the run:** it reaches t_end; no stop (`stop_flagged`, the deadline); no refusal; no chunk failing the retry ladder.
- **S2, convergence:** **no flagged chunk.** The iterates per chunk (mean and maximum) and the host restores are reported.
- **S3, the corrected construction gates** (W4b-2's G-run, with the meters its review asked for):
  - **The host books:** |resid_ss| at t_end (ParFlow's own storage terms; the specific-storage-consistent residual, W4b-2h's review)
    ≤ **one tenth of the rung's smallest decision volume**: **0.35 L for V8** (the S_eq margin 0.0070 × P_box 0.4945 m³ = 3.46 L)
    and **13.4 L for V4** (the loam criterion's margin 0.05 × 3.3921 − 0.0361 = 0.1335 m³). The old clause (1e-3 × rain) is
    replaced, as W4b-2's review asked ("tolerances set against the smallest decision-relevant metric").
  - **The network closure** ≤ 1e-8 m³.
  - **The sub-model closure by C_sub** (W4b-2n A): |E| ≤ 1e-6 m³ + 1e-8 G per run, over every sub-model including the drywell's 43
    slices. The old relative clause per slice is not used (W4b-2n: a meter defect on empty slices).
  - **The control's schedule identity** (§2.2).
- **S4, M47 and M49:** M47's books (W4b-2d: the carry recurrence, the clipped convergence residual |A − max(R + c, 0)| ≤ tol_cap,
  the separate debt check) and the piece checks as fixed in W4b-2g (the law, the cells, the exported cap and read-back), on the
  run's own segments. The carry is reported beside tol_cap.
- **S5, the exchange gap** (W4b's interpretation condition): the cumulative exchange gap after the correction ≤ 1 % of the
  cumulative exchange.
- **S6, the cost (reported):** the wall per chunk, the native runs per chunk, and the projected cost of stage B.
- **Reported on every run:** the per-cell, per-step balance of the sump sink against the infiltration out of the pond (W4b-2g's
  §10-5, carried forward), the pond peak against 0.065 m, the drywell's activity, rejections and trips, and the far share.

### 3.4 A-R: the references' tolerance pair

- **What runs:** each reference deck the readings use, with its nonlinear ResidualTol 10× tighter than its archived value (read from
  the deck before the run) and everything else as archived: V8 open and blocked; V4 RC and FO for {clay, loam} × {dry, wet}. Each
  is read with its own banked meter (W4b-2 §0.2, §0.3).
- **The rule:** a reference stands when each registered quantity it supplies changes by at most **one third of the smallest margin
  of a criterion that uses it**:

  | reference | quantity | archived | its margin | the tolerance |
  |---|---|---|---|---|
  | V8 open | CQ ratio | 1.2225 | 0.1475 (to 1.37) | 0.0492 |
  | V8 open | S_eq(0.50) | 0.9870 | 0.0070 (to 0.98) | 0.0023 |
  | V8 blocked | storm-2 gain | 0.0166 | 0.0334 (to 0.05) | 0.0111 |
  | V4 RC clay dry | R | 2.7702 m³ | 0.5161 (dry > wet) | 0.1720 m³ |
  | V4 RC clay wet | R | 2.2541 m³ | 0.5161 (dry > wet) | 0.1720 m³ |
  | V4 RC loam dry | R | 3.4282 m³ | 0.1335 (the 5 % rule) | 0.0445 m³ |
  | V4 RC loam wet | R | 3.3921 m³ | 0.1335 (the 5 % rule) | 0.0445 m³ |
  | V4 FO clay dry | R | 1.8730 m³ | 0.8972 (RC > FO) | 0.2991 m³ |
  | V4 FO clay wet | R | 1.4765 m³ | 0.7776 (RC > FO) | 0.2592 m³ |
  | V4 FO loam dry | R | 2.6410 m³ | 0.7872 (RC > FO) | 0.2624 m³ |
  | V4 FO loam wet | R | 2.4740 m³ | 0.9181 (RC > FO) | 0.3060 m³ |

- **A reference that does not stand** makes every criterion that uses it "no target" in stage B. The archived reference is the
  reading's reference when it stands; the tighter rerun is reported beside it.
- This tests the solver tolerance only. The references' spatial resolution (DX 0.0625) stays a limitation (§9).

### 3.5 Stage A's reading

| rung | proceeds to stage B when | otherwise |
|---|---|---|
| V8 | A0 passes; A1 passes S1–S5; both V8 references stand | "not run (screen)", with the failing items |
| V4 | A0 passes; A2, A3 and A4 pass S1–S5; the eight V4 references stand | "not run (screen)", with the failing items |

A rung that does not proceed needs Arik's call (a new registration or an amendment) before any of its stage B runs. Stage A's
reading is written once (`W4b3_SA.json`), and the record of stage A is committed with it. An amendment to stage B, if any, is
registered after that and before any stage B run.

## 4. Stage B, the rungs (only where §3.5 allows it)

### 4.1 The runs

- **V8:** open and blocked at L1 and L2 (refine 1 and 0.5), each with its matched control. A1 is the open L1 run. New: open L2,
  blocked L1, blocked L2.
- **V4:** {clay, loam} × {dry, wet} × {RC, FO} at L1 and L2, each with its matched control. A2, A3 and A4 are three of the L1 runs.
  New: RC clay wet, RC loam wet, FO clay dry, FO clay wet and FO loam wet at L1; all eight at L2.
- Every run uses G2r (§2.1) and passes the screen gates S1–S5 (§3.3) to be read. A run that fails them is a construction failure: it
  is reported, and the criteria that use it read "not readable".

### 4.2 The criteria (W4b-2 §3.2, unchanged)

| rung | criterion | levels | reference |
|---|---|---|---|
| **V8 open** | the storm-2 / storm-1 CQ ratio ∈ **[1.07, 1.37]**; **S_eq(0.50) ≥ 0.98** | L1 and L2 | 1.2225; 0.9870 |
| **V8 blocked** | the storm-2 gain **≤ 0.05** | L1 and L2 | 0.0166 |
| **V4** | **R_RC > R_FO** in all four cases; **clay: R(dry) > R(wet)**; **loam: \|R(dry) − R(wet)\| / R(wet) < 0.05**; magnitudes reported | L1 and L2 | §0.2 |

**Pass rules (W4b-2's):**
- A criterion passes when it holds at every listed level. A level-dependent reading is "chunk-sensitive" and fails.
- **W4b-3 PASS** = V8 and V4 within their criteria.
- A criterion whose reference does not stand (§3.4) is "no target". A criterion that needs an unreadable run is "not readable".
- A miss is a representation finding. There is no rerun without a registered change.

### 4.3 Reported beside the criteria

- Every magnitude against its reference, with its margin.
- V8: V_tot(0.50) / S_drain against the references' 0.9734 / 0.9834, and the literal gain.
- V4: the overflow (edge runoff), the network's end storage and the books beside R. The RC − FO contrast against the references',
  with W4b-2's review correction in mind (its FO controls were 150.7–202.2 L low).
- The change from W4b-2's readings for every criterion that both packages read.

## 5. Predictions (registered; separate from the readings)

| | prediction | basis |
|---|---|---|
| **P1** | A0 passes | the two halved chunks are the only schedule-rule difference on the window |
| **P2** | A4 (FO loam dry, the full storm) passes S1–S5 with no flag | G2r on its own construction past 0.375 d |
| **P3** | A2 (RC loam dry) passes S1–S5; its wall is ≤ 40 s per chunk | K_rc (W4b-2c) ran RC loam dry; RC costs 1.4–2.1 × FO |
| **P4** | A1 and A3 (clay) each flag at least one chunk in the first wetting, so neither passes S2 | W4b-1d R-E; G2's WL / area were built on loam |
| **P5** | every V4 reference stands under A-R | R is an end-state θ integral |
| **P6** | the V8 references stand under A-R | uncertain: the open reference's books are about 18 L, against the S_eq margin of 3.46 L |
| **P7** | if V8 runs in stage B: the ratio passes and S_eq still fails (< 0.98) at both levels | W4b-2's V8 finding is the vessel in the gap, not the coupling interval |
| **P8** | if V4 runs in stage B: all three V4 criteria pass at both levels | W4b-2's post hoc readings were within +2.4 / +1.8 / −1.6 % |

P4 predicts that the screen stops both clay arms. If it holds, neither V8 nor V4 proceeds to stage B in this package, and the
record says so.

## 6. What is built (tests first; mock tests without ParFlow)

- **T1, G2r's controls:** on C_id's schedule, the M41′-form controls of §2.1 equal G2's archived M44 `chunk_controls` and carried
  steps, chunk by chunk (arithmetic, no ParFlow).
- **T2, G2r runs:** `run_coupled` with M47, M49 refresh at two pieces, the adaptive rule and on_limit "flag" on a mock host: the
  schedule snaps to every switch and reading time, no halving, the M41′ controls per chunk, `stop_flagged`.
- **T3, the matched control:** `pair`'s control receives the coupled run's times, the IC, the rain, the host tolerance factor, the
  host step cap per chunk, the restart split and the carried-step rule; the schedule identity holds; a missing setting fails.
- **T4, V8's top storage from the checkpoints:** equal to the `top_cells` hook's samples on a run that has both (a mock, and W4b-2's
  V8 archive where it holds the checkpoints); with `final_checkpoint` the end sample appears once.
- **T5, the drywell under M47 and M49:** on a mock with the junction and the backing-up rule: the carry recurrence, the clipped
  residual, the books, a refresh drain per piece on the channel's sump cells while the drywell (no sump cells) fills only through
  the junction; a failure in a piece restores the chunk with the carry.
- **T6, the screen gates:** S1–S5 on constructed records (each clause fails alone), resid_ss against the rung tolerances, C_sub, the
  network closure, the generic M47 books and piece checks on 21-segment networks, the exchange gap, the sump balance report.
- **T7, A0's reading:** W4b-2g's carry-aware readers on A0 against G2 (the archive), the thresholds at equality, the schedule-difference
  report.
- **T8, A-R:** the deck's archived tolerance read, the 10× tighter value written, nothing else changed (a deck diff), and each
  reference meter equal to its banked reading on the archived output.
- **T9, a pre-M49 golden for one piece** (W4b-2g's carry-forward): the one-piece path against a fingerprint recorded before M49's
  commit, with the checkpoint contents.
- **T10, the driver** (`parflow/cases/w4b3.py`): the stages refuse out of order; records are written once; the deadlines; stage A's
  reading table (§3.5) on constructed inputs; stage B's criteria and pass rules (§4.2) on constructed readings; the predictions'
  scoring.
- **The binding** (W4b-2g's carry-forward): the manifest lists every file the readers open (traced, not assumed), the test helpers
  the package's test files import, and the archives read; each stage that reads another stage's record records that record's digest.

## 7. Order, costs and conduct

**Order:** B (the tests and the source closure) → A0 → A4 → A2 → A3 → A1 → A-R (10 runs) → SA (stage A's reading, written once,
with stage A's record committed) → stage B in this order where allowed: V4 L1 (5 new runs), V4 L2 (8), V8 L1 blocked, V8 L2 (2) →
E → S → the record → Codex's landed review → Arik's call.

**Predicted cost** (§0.1, §0.2; the wall per chunk under G2r is W4b-2's × about 2–4 for the host tolerance and the step cap):

| run | chunks (about) | predicted wall | hard deadline |
|---|---|---|---|
| A0 | 80 | 25 min | 90 min |
| A4, FO L1 | 190 | 60 min | 3 h |
| A2, A3, RC L1 | 190–230 | 2 h each | 6 h each |
| A1, V8 L1 | 200–280 | 40 min | 2 h |
| A-R, each reference | — | 1 h | 3 h |
| a stage B L2 run | 2 × its L1 | 2 × its L1 | 3 × its prediction |

The matched controls add about 10–20 %. A run beyond 3 × its prediction stops at its deadline and is a cost finding (S1 fails).
Stage A's total is about 7 h of runs plus A-R's 10 h at most. Stage B's is about 30 h if both rungs proceed.

**Conduct:**
- Every launch is gated on AC in the launch command itself: `pmset -g batt | head -1 | grep -q "AC Power" || exit 1`. A battery
  launch needs a logged deviation and Arik's explicit authorization first. Long jobs and tests run under `caffeinate -s -i`.
- One native run at a time; I4-style costs are measured alone.
- Tests before code. No closure edit during B, a run or a test run. No commit between B and SA, or between the first stage B run and
  S, except the stage A record at SA.
- Deviations are logged before the affected reading; a continuation after a failure needs Arik's call.
- Every record is written once; the archive is `~/parflow-runs/w4b3/` (fresh).
- A Codex run is awaited by its sentinel file, never by a line in its log.

## 8. Out of scope

- N (W4b-2's non-filling case; its reading stands), V5, the long storms.
- The sparse-mode closure and W5's dense-vs-sparse comparison: the next package.
- Any change to the contact, to M23–M26, M32, M34, M36, M47 or M49; M27; any parameter fitted to a reference.
- The references' spatial convergence (§9).

## 9. Limits (what this does not establish)

- **The configuration's transfer** is a screen: A0 ties G2r to G2 on one window only, within G2's own tail. G2 itself is not
  converged (W4b-2g record §13).
- **The references** are tested for the solver tolerance only. Their resolution (DX 0.0625) has no convergence result.
- **The contact pathways and the storage law** (W4b-2 §8, items 2 and 3): a V4 pass would not validate the pathways, and V8 tests M26
  outside the regime it was derived in.
- **Clay:** the W4b-1d clay limitations are not addressed. A clay result is transfer evidence with that limitation.
- **The FO control** differs from RC in two ways (the drywell and the open subsurface), as W4b-2's reference record says.

## 10. Deviations

None before the Codex prereg review.

## 11. Amendments before the build (Codex's prereg review, 2026-11-23)

The review is `validation/sanity/W4b-3_prereg_critical_review__2026-11-23.md` (untracked; sha256 4d55491b...): "Amend before building",
13 findings (seven P1). It verified G2's settings, C_id's provenance, W4b-2's readings and costs, the code blockers and the reference
decks. Where §11 and the text above differ, §11 governs.

### 11-1 G2r as an executable configuration (finding 1)

- **The chunk rule, exactly as the ladder runs it:** the nominal chunk 5 min raining and 30 min dry, × refine; the adaptive cap with
  `adaptive_ratio` = 0.3 × refine (the ladder scales both); q_max extrapolated as the coupler does; the 1e-4 d adaptive floor;
  rounding to the host's base unit; the `min_chunk_frac` 0.5 remainder split; snapping to every rain switch and reading time; the
  recursive integer-unit piece lengths (`piece_lengths`). The build reads each of these from the code and cites it (§8-1).
- **The carried-step algorithm, not a history:** G2's `carries` array is an observed history. G2r uses the host's M41′ algorithm as
  implemented, including the piece-to-piece carry, the retries and the restoration. The build cites the code.
- **Every inherited setting is listed in the driver's arm record:** `profile="discrete"`, `mapping="layers"`, `capacity_law="axial"`,
  `min_chunk_frac` 0.5, the lumped contact with M32, M34 and M36, the feedback dictionary, the host tolerance factor 0.001, the inner
  fractions, `substep_record`, `network_record`, `checkpoints` and `final_checkpoint`, `stop_flagged` 3.
- **`elevation` follows the construction (W4b-2 §2.1):** True on the terrain-following hosts (the pad, FO) and False on RC, where the
  M9 face rule's jumps are zero by construction. "Every other setting is G2's" in §2.1 does not override this.

### 11-2 A0 split into an exact identity and an endpoint comparison (findings 2, 3)

- **A0a, the controls' identity on the archived schedule:** G2r's controls and carried-step algorithm, run with `schedule=` C_id's 80
  chunks. It must equal G2 bit for bit: results, iterates, checkpoints and the native evidence (W4b-2g's I0 parts, with G2 as the
  reference). This separates the controls' form from the schedule rule. (W4b-2u: C_id, in the M44 form, equalled H32′, in the M41′
  form, on the same schedule.)
- **A0b, the adaptive rule on the FO window:** G2r on the adaptive rule, the FO window's storm and reading times, to t_b. It is
  compared with G2 at the eight registered endpoints only. These are chunk boundaries in both runs, so no interpolation is needed.
  - The reader is W4b-2v's own-schedule arm reader (`arm_read`, `arm_acceptance`), with A5′ (carry-aware) and the M2 meter. The
    population is W4b-2u E's 1,640 comparable OBS keys, frozen, with their budgets b (W4b-2q's τ / 9). The constants are exact:
    G2 − D160's OBS maximum **2.606604330443991 b** and count above b **109**.
  - **A0b passes when** both hold: (i) the departure, max |A0b − G2| / b ≤ 2.606604330443991, with at most 109 items above b; and
    (ii) no deterioration, max |A0b − D160| / b ≤ 2.606604330443991, with at most 109 items above b. Clause (ii) closes the
    triangle-inequality gap that the review found.
  - The dense kinds are not read on A0b: their reader needs the fixed parent/sample structure (`w4b2u.py:889`, `:956`). They are
    reported as "not read (schedule-bound reader)".
  - A pass is **FO-window continuity evidence**. It is not evidence that G2r stands for G2 on other storms; that evidence is the
    other arms'.
- **P1 is corrected:** the schedules differ at more than the two halvings. The review's RD-SCHEDULE finds three different proposed
  lengths at G2's archived states: chunks 62 and 68 (0.001736 → 0.003472 d) and chunk 73 (0.004066 → 0.004189 d), the dry-out.
  After the first difference, more differences can follow. **The new P1:** A0a passes (bit for bit), and A0b passes.

### 11-3 Conservation, numerical sensitivity and representation, kept apart (finding 4)

- **The books at the decision times:** |resid_ss| over each decision window ≤ the rung's tolerance. For V8 the windows are (0, 0.5)
  and (0.5, 1.0) d (CQ), the state at 0.5 d (S_eq), and (0, 1.1) d. For V4 the window is (0, 0.9) d. The tolerances are exact:
  V8 0.0070 × 0.49450 / 10 = 3.4615e-4 m³; V4 (0.05 × 3.3921 − 0.0361) / 10 = 1.33505e-2 m³.
- **Joint allowances:** a criterion that combines runs (V4's) needs the sum of their |resid_ss| ≤ the tolerance.
- **The numerical sensitivity:** L1 against L2 on each criterion's quantity. W4b-2's rule stays: a criterion whose pass or fail
  differs between the levels is "chunk-sensitive" and fails. **New:** when the levels agree but |L1 − L2| is more than one third of
  the criterion's margin at L1, the reading is "numerically unresolved".
- **"A miss is a representation finding"** holds only when the run's gates, the books at the decision times and the sensitivity all
  pass. Otherwise a miss is "numerically unresolved" or "not readable".
- **Event budgets are reported** beside the end readings: for each storm, gap and recession window, the rain, runoff, exchange,
  network storage, outflow and host storage change.
- These are conservation and sensitivity tolerances, not bounds on the observables' errors (the review's W4b-2 counterexample:
  FO deficits of 150.7–202.2 L beside residuals of 3.7–21.1 L).

### 11-4 The construction gates restored and completed (finding 5)

- **G-M26:** C_top as built equals W4b-2 §2.2 and §2.4's values to 1e-6 m³, and Σ V_max = S_eff to 1e-9, for every construction and
  antecedent state run.
- **G-M5:** W4b-2's B6 and B7 tests pass. The drywell's geometry, backing-up, contact, placement, conservation and host-seal checks
  are kept, beside T5.
- **C_sub, exactly** (`network/pids_network/exchange/closure.py:29`): E = Σ |e_chunk,part| over the complete part inventory (every
  segment's sub-models and all 43 drywell slices), with E ≤ 1e-6 m³ + 1e-8 G once per run. A missing part fails.
- **Every gate** requires finite values, complete records and full time coverage. A missing value fails.
- **The matched control's host** is checked too: its books, its completeness and its schedule identity.
- **S5's exchange gap** uses the existing numerator and denominator (W4b's definitions). A zero cumulative exchange with a zero gap
  passes; a nonfinite value fails. The gross exchanges and the gap per decision window are reported beside the cumulative ratio.

### 11-5 The M47 / M49 audit on each constructed network, and the meters (finding 6)

- **The audit is bound to the construction:** the segment IDs, sump-cell ownership, links, sub-model parts and drywell geometry come
  from the constructed network, not from fixed counts. Archived networks: V8 open and RC have 21 segments and 20 links; V8 blocked and
  FO have 19 and 18 (the review's RD-NETWORK).
- **M47's full contract:** the recurrence, the clipped residual, the debt, the final carry, the ledger's pending, nonnegative
  delivery and the network inflow reconciliation. The drywell (no sump cells, zero native capture) has its junction transfers and its
  wall exchange accounted separately.
- **M49 on new runs:** the exported cap and per-piece read-back are required (`d060468`); the refresh law is exact (request =
  min(W / d_i, cap)); the piece captures reconcile to each segment's booked capture; the host's removal is within each piece's
  request. The cell inventory is checked against the constructed sump cells. Archived G2 (no exported cap) is read on a labelled
  legacy path.
- **The meters:** an M2 meter stage (W4b-2u §8-7's replay, the pieces aggregated) runs for A0b and A4, the FO networks its reader
  supports. On them: the metered sink equals the booked capture per chunk (|cap + src_R| ≤ 1e-12 m³), and **the per-cell, per-step
  sump balance** is read from the meter's per-step terms (`cls_src_R` against `cls_infil`, per row and step). On V8 and RC the meter
  reader is fixed to the FO network: the meter link and the balance report read "not available (FO-fixed meter)", a stated limit.
  The meters' deadlines are 30 min each.

### 11-6 A-R as chained reruns with identified baselines (findings 7, 8)

- **The decks:** the ten references are 24 phase decks under `~/parflow-runs/trench_v1/runs/`: four phases for each V8 reference and
  two for each V4 reference, 14 of them restart-dependent. All use ResidualTol 1e-6 (the review's RD-REF-DECKS). A-R runs them at
  **1e-7**.
- **The chain:** each tightened phase starts from its tightened predecessor's output. T8 separates the unchanged deck settings from the
  restart contents that must change. The driver binds the phase order, the decks, the input hashes, the executable, the meters, and a
  complete-run requirement per chain.
- **The baselines:** first, each reference meter on the archived local output must reproduce the local series. For example, RC loam
  dry is 3.4291109 m³ locally against the July constant 3.4282 m³. Then the tightened chain is compared with the local archive. The
  registered targets (§0.2's constants) are unchanged for the criteria.
- **The rule:** §3.4's one-third margins, with unrounded margins. Also, the complete tightened tuples are evaluated against the
  criteria.
- **The claim is limited:** one tolerance pair shows sensitivity to that perturbation, not convergence. A-R does not test the native
  time step, V8's CQ integration and output cadence (dumps every 0.015 d in storms and 0.01 d in the gap and recession), the sampling
  of the blocked vessel's maximum, the spatial resolution or the geometry.
- **The storage convention:** the reference R is a θ integral. The represented R includes specific storage, which is reported
  separately.

### 11-7 The screen arms and the proceed rule (finding 9)

- A1–A4 are **selected screens**: the pad, the drywell on both soils, and the dry-loam FO case. They are not evidence that blocked V8,
  the wet starts or clay FO are easier. S1–S5 on every stage B run protect those cases.
- **The proceed rule is whole-rung:** one failed screen arm or one reference that does not stand blocks the whole rung at SA ("not
  run (screen)" or "not run (reference)"). §3.4's "no target" wording is withdrawn for stage B.
- **Reusing A1–A4 as stage B's L1 runs** holds only while their construction, controls, meters and gates remain applicable. Any
  amendment after SA states whether they remain admissible, and why.

### 11-8 Stopping, outcomes and the predictions' scoring (finding 10)

- `stop_flagged` 3 is **three flagged chunks in a row** (`coupler.stop_rule`). S2 still fails on the first flag.
- **Outcome categories:** criterion pass; criterion fail (a representation finding, §11-3); chunk-sensitive; numerically
  unresolved; construction failure (not readable); not run (screen); not run (reference); not attempted.
- **P4's first wetting:** the chunks before the reference's t_fill, that is V8 0.075 d and RC clay dry 0.27 d (W4b-2 §0.2, §0.3).
- **P3's cost:** the coupled run's wall per chunk, without its matched control.
- **P7 and P8** are "unscored" when their rung does not reach stage B or a prerequisite reading is unreadable.
- **The screen sequence:** each A arm runs whatever the earlier arms read. A screen failure is a reading, not a stage failure. A
  stage failure (a crash, a refusal, a binding failure) stops the sequence and needs Arik's call.

### 11-9 The build and the binding (finding 11)

- **Added to §6:** the endpoint reader for A0b (11-2); the M2 meter stages (11-5); the restored gates (11-4); and the failure modes
  above.
- **T4:** W4b-2's V8 directories hold no checkpoints (the review's RD-CHECKPOINT). T4's evidence is the mock comparison, plus a native
  self-check on A1: the end value from the final checkpoint equals the one from the run's end fields.
- **T9:** the pre-M49 goldens are the fingerprints in `test_w4b2c.py`, `test_w4b2t.py` and `test_w4b2w.py`, recorded before M49's
  commit `47be373`, together with W4b-2g's I0 (G1 = D80 bit for bit, checkpoints included). T9 cites them and runs them.
- **The binding:** the manifest adds the executable, its libraries and the configuration identities. The source closure is hashed
  before the build suites and verified after them, and the manifest is verified at every stage's entry and exit. After SA, a stage-B
  binding (B2) re-hashes the closure and binds the admitted A runs by their digests.
- **Carried forward and mandatory:** the carry-aware delivered and captured readers (A5′, and Z9's P family if Z9 is used); the
  piece-meter link (11-5).

### 11-10 Resources (finding 12)

- **Deadlines** cover the coupled run and its matched control together. The meter stages and the reference chains have their own.
  A hard deadline is the parent's process-group termination with a termination record (W4b-2g's launch mechanism), not
  `wall_cap_s`.
- **Stage A's allowance:** at most 30 h of native runs, references included. That is the sum of: A0a 75 min, A0b 75 min, A4 3 h,
  A2 6 h, A3 6 h, A1 2 h, and the ten reference chains at 3 h each. The deadlines' sum is about 49.5 h, so the allowance, not a single
  deadline, is the limit. A launch's deadline is min(its cap, the allowance left).
- **Stage B's estimate:** about 34 h for the new runs before their controls (the review's arithmetic), with a 50 h allowance.
- **The run lock and the disk thresholds** (50 GB at a launch, 20 GB stop) are restored from W4b-2g. "One native run at a time" is
  enforced by the lock.
- The AC gate's evidence (the `pmset` line) is recorded for every launch.

### 11-11 §0's shorthand corrected (finding 13)

- "Within 0.5 % of D80's distance" is the median residual-distance ratio ρ: 0.52 % on OBS (G2 − D160) and 1.27–1.50 % across the
  dense kinds. The signed progress s is a different statistic.
- The executable thresholds use the exact maxima (11-2). The prose keeps the rounded values.
- The old relative closure clause failed on the channel and FO cases too, not only on the empty drywell (W4b-2n A: 11 runs).
- §0.2's V4 constants are the July record's; the local W0 reference outputs differ slightly (11-6).

## 12. Amendments before the build (Codex's second prereg review, 2026-11-23)

The review is `validation/sanity/W4b-3_prereg_critical_review2__2026-11-23.md` (untracked; sha256 ca024609...): "Amend again before
building". Six findings resolved, seven partly. It verified, read only: all 639 of G2's native decks pass the deck audit; W4b-2v's
own-schedule readers read an 80-chunk M47/M49 archive and a 160-chunk one; the frozen OBS constants reproduce exactly (2.606604330443991
b at depth row 8, t = 0.29165 d; 109 items above b); the 24 reference decks and 14 restart dependencies are present. Where §12 and
§11 differ, §12 governs.

### 12-1 A0a's identity on a frozen common schema, with its meter (review 2)

- **The compared schema** is frozen in the driver before A0a runs: the results arrays (V_seg, seg_capture, seg_delivered, seg_carry,
  the ledger, the host rows and the piece rows), the iterates' scientific fields, the checkpoints' scientific state, and the native
  decks and logs. Three groups are excluded by design: the `m44_*` arrays (M41′ has none), and the M49 exports added after G2
  (`cap_m_d`, `removed_m3`, `capture_m3`). Every other field must be equal bit for bit.
- **Verified independently on A0a:** the new exports (the cap equal to the coarse cap recomputed from the chunk's state; the per-piece
  read-back reconciling to the booked capture) and the realized controls (the deck audit: host caps rnd(chunk / 32), radial 1/128, 40
  network steps).
- **A0a's meter:** an M2 meter, compared with G2's M2 meter under W4b-2g §11-3's normalization (the `no_solve` field exempt; zero
  conversions).
- A0a is the regression test for changing the controls' form. It is not a transfer test.

### 12-2 G-M26 for RC (review 5)

On RC, M26's capacity check is three equations: the channel's Σ V_max = S_eff (the channel's), the drywell's V_max = S_dw, and the
network total = S_eff + S_dw, each to 1e-9 m³ (W4b-2's V4 gate, `w4b2.py:554`). On the pad and FO, Σ V_max = S_eff as before.

### 12-3 The meters, narrowed and completed (review 6)

- **The report is "sink against infiltration", labelled as such.** It is not a cell balance. Per region-row (five cells, one top cell)
  and per step: `cls_src_R` against `cls_infil`. The build proves the source-to-sump mapping first: the native source field is nonzero
  only on the sump top cells. The full cell balance (storage, specific storage, pond change, rain, lateral and boundary transfers) is
  not claimed.
- **An M2 meter runs for every FO run:** A0a, A0b, A4 and every stage B FO run. On each one, the independent link is required **per
  piece and per row** (one sump cell per row on FO): the piece's booked capture plus its metered source is within 1e-12 m³, for every
  piece and row (complete coverage; a missing piece or row fails). The chunk-level identity is reported beside it.
- **On V8 and RC** the meter reader is fixed to the FO network. The piece audit there is the coupler's own exported read-back only.
  The interpretation is narrowed to match: the piece law on V8 and RC is checked against the coupler's books, not against an
  independent meter.
- The build verifies the M2 meter on a run of another chunk count before stage A (W4b-2v's 160-chunk S1 was metered).

### 12-4 The numerical-sensitivity rule, exactly (review 4)

For each criterion: a scalar q, a pass predicate, and a nonnegative distance d(q) to the decision boundary:

| criterion | q | passes when | d(q) |
|---|---|---|---|
| V8 open ratio | CQ_2 / CQ_1 | 1.07 ≤ q ≤ 1.37 | distance from q to the nearer of 1.07 and 1.37 |
| V8 open vessel | S_eq(0.50) | q ≥ 0.98 | \|q − 0.98\| |
| V8 blocked | the storm-2 gain | q ≤ 0.05 | \|q − 0.05\| |
| V4 RC > FO (each of four) | R_RC − R_FO | q > 0 | \|q\| |
| V4 clay | R_RC,dry − R_RC,wet | q > 0 | \|q\| |
| V4 loam | \|R_dry − R_wet\| / R_wet (RC) | q < 0.05 | \|q − 0.05\| |

A denominator (CQ_1, R_wet) that is not finite and positive makes the criterion "not readable". With q1 and q2 at L1 and L2:

1. **Not readable:** a contributing run fails S1–S5 or the decision-window books (11-3). This has precedence over everything below.
2. **Chunk-sensitive (fails):** the pass predicate differs between L1 and L2.
3. **Numerically unresolved:** the predicate agrees, but |q1 − q2| > min(d(q1), d(q2)) / 3. When d = 0, any nonzero |q1 − q2| is
   unresolved.
4. **Pass or fail:** otherwise. A fail is a "representation finding (screened)". It survived the conservation and the L1 / L2 checks.
   It does not separate representation error from the reference's own, spatial or shared numerical errors.

**The books at the gain's maximum:** for V8 blocked, the books over (0, t_max) are also within the tolerance, where t_max is the
sampled time of max V_tot[0, 0.50].

### 12-5 T9, the checkpoint regression (review 11)

T9 is a new test. The mock one-piece M47 run's checkpoint contents (every key; arrays exact) must equal an immutable fixture generated by
the coupler at `47be373^` (the commit before M49). The build generates the fixture once from a temporary copy of that revision,
records the generation command and the fixture's sha256, and commits the fixture before the test runs against the current code. The
inherited `_coupler_fp` goldens (results and iterates) and W4b-2g's historical I0 stay as separate evidence.

### 12-6 The decision table (review 10)

- **Precedence** of a criterion's outcome: 12-4's order. A rung's outcome is "not run (screen)", "not run (reference)" or "not run
  (allowance)" when SA blocks it.
- **A deadline termination** is a completed negative screen reading (S1 fails), recorded as terminated. **Allowance exhaustion**
  before a launch is "not attempted (allowance)", recorded. **A stage crash** (an exception, a refusal, a binding failure) stops the
  sequence; Arik's call.
- **The predictions:**

  | | hit | miss | unscored |
  |---|---|---|---|
  | P1 | A0a and A0b pass | either is read and fails | either is not attempted or crashed |
  | P2 | A4 passes S1–S5 with no flag | A4 is read and fails S1–S5 (a termination included) | A4 not attempted or crashed |
  | P3 | A2 passes S1–S5 and its coupled wall ≤ 40 s per chunk | A2 is read and fails either | A2 not attempted or crashed |
  | P4 | A1 and A3 each flag a chunk that starts before t_fill (V8 0.075 d; RC clay dry 0.27 d; a chunk straddling t_fill counts) | both are read and either has no such flag | either not attempted or crashed |
  | P5 | all eight V4 references stand | one is read and does not stand | a chain incomplete |
  | P6 | both V8 references stand | one is read and does not stand | a chain incomplete |
  | P7 | V8 readable at both levels: the ratio passes and S_eq fails at both | readable and otherwise (chunk-sensitive included) | V8 not run, not readable, or numerically unresolved |
  | P8 | all three V4 criteria pass at both levels | readable and any fails (chunk-sensitive included) | V4 not run, not readable, or numerically unresolved |

### 12-7 The meters, the allowances and the order (review 12)

- **The M2 replays are outside the native allowances.** Each has its own deadline (30 min at L1, 60 min at L2) and is reported. About
  11 FO meters in all (A0a, A0b, A4, three B FO runs at L1 and four at L2): at most about 9 h of meter deadlines.
- **The reference chains' order:** the two V8 chains first (the cheaper complete rung), then the eight V4 chains (RC loam dry, RC loam
  wet, RC clay dry, RC clay wet, FO loam dry, FO loam wet, FO clay dry, FO clay wet).
- **§11-10's "That is the sum of" is corrected:** the deadlines sum to about 49.5 h. The 30 h allowance is a separate cumulative cap,
  which can leave later chains unattempted.
- **The package total:** B with its suites (about 2.5 h, as W4b-2g's B), stage A within 30 h of native runs plus its meters, B2 (about
  20 min), stage B within 50 h of native runs plus its meters.

## 13. Build readings (2026-11-30, before B)

The build ran on Arik's "Build now" (2026-11-23). Tests came before code (commits `87edbdb` to the last build commit). This section records
what the build read from the code and the archives, and the decisions the text above does not settle. §11-1's references to "§8-1" are to
this section. Nothing here changes a criterion, a tolerance or a prediction. Where a decision below interprets the text, it is marked
**(interpretation)** for the landed review.

### 13-1 G2r, read from the code (§2.1, §11-1)

- **G2r equals G2's call** less the four excluded keys (`schedule`, `chunk_controls`, `log_header`, `wall_cap_s`) and the construction keys
  (T1c, on W4b-2g's captured call). `elevation` follows the construction (T1d).
- **The chunk rule** (`w4b_ladder.coupler_for`, `w4b_ladder.py:1110-1117`; `coupler.chunk_length`, `coupler.py:953-979`):
  - the nominal chunk `ph.rnd(DT_STORM or DT_REC × refine)`, 5 min raining and 30 min dry (`w4b_ladder.py:35`);
  - the adaptive cap `adaptive_ratio × d_s / (1.05 q_max)` with `adaptive_ratio` 0.3 × refine and `d_s` 0.05 m (`w4b_ladder.py:37`);
  - q_max extrapolated, `q_hat + max(q_hat − q_prev, 0)` (`coupler.py:958`);
  - the floor `dt_h_min` 1e-4 d (`coupler.py:213`, `:962`);
  - the `min_chunk_frac` 0.5 remainder split to the next switch or t_end (`coupler.py:969`);
  - rounding to the host's base unit 1e-6 d (`coupler.py:976-978`);
  - the switches: every rain edge and every registered extra time (`w4b_ladder.schedule_switches`, `:83`); V4 runs the ladder's default
    storm with the switch at 0.6 d (`w4b_ladder.py:1110`).
- **The pieces:** recursive halving on the base unit (`ParFlowHost.piece_lengths`, `parflow_host.py:1098`).
- **The carried step** (`ParFlowHost._run_native`, `parflow_host.py:963-974`, `:1062`): the first native step is the previous run's last
  printed step (or dt / 5 on the first chunk), clamped once to the cap; the cap is `rnd(dt × 1/32)` under M41′ and `max_step_abs` under M44.
  On C_id's schedule the two caps are equal at every chunk (T1a), and every piece runs at its whole chunk's cap (`parflow_host.py:1126`).
- **T2** runs G2r's Coupler on a two-piece mock: every switch and t_end is a chunk boundary, no chunk is halved, no chunk exceeds its
  nominal length, and the controls hold at every chunk.

### 13-2 The archives read at B (§11-6, §11-9, §12-1, §12-3)

A read-only trial of B's readings on 2026-11-30 passed every item:

- **A-R's registry:** 10 references, 24 phase decks, 14 restart-dependent, all at ResidualTol 1e-6. A later phase reads one file only:
  its predecessor's final press.
- **The local baselines:** the summary rebuilt from each reference's archived outputs equals its archived summary bit for bit (times,
  press, θ, overland sums, the meter plane). The series extracted from it equals the banked local series. The local values:
  V8 open ratio 1.2225187467959249 and S_eq 0.9870204397625003; V8 blocked gain 0.016594231982486156; R (m³) RC loam dry
  3.4291108977751596, RC loam wet 3.3922205381093207, RC clay dry 2.7705720292315776, RC clay wet 2.2538785744172083, FO loam dry
  2.6409739430528503, FO loam wet 2.4739800878828455, FO clay dry 1.873329885042922, FO clay wet 1.4763358931628006.
- **The source-to-sump mapping on G2** (545 source fields): nothing in the sealed trench cells; in the top layer, only the sump top cells.
- **The controls audit on G2:** 160 booked piece decks at MaxStep `rnd(chunk / 32)`; every booked sub-model march capped at chunk / 128,
  with its steps within the cap; M43 at 40 substeps a chunk.
- **G-M26** passes for all 11 constructions (§12-2's three equations on RC).
- **A0b's reader:** on G2's archive it reproduces W4b-2g's 1,800 G2 items (value, budget, read status). The comparison reproduces G2 − D160
  on the frozen population: 1,640 keys, 2.606604330443991 b at depth row 8 (t = 0.29165 d), 109 items above b. The population's sha256
  is `8d634d80...` (recorded in B).
- **The M2 meter on another chunk count** (§12-3): W4b-2v's 160-chunk S1, read with its registered (lag) identity: A5 passes at all eight
  endpoints.

### 13-3 Construction decisions

1. **The meter geometry follows the FO soil.** W4b-2q's `rep_geom` uses FO loam's porosity. §12-3 meters every FO run, and stage B has
   FO clay runs. `meter_geom` builds the same geometry and region for the run's own soil (TM1: loam equals `rep_geom`).
2. **A-R runs the archived phase decks directly** (`$PARFLOW_DIR/bin/run <name> 1`, W4b-2k's bounded runner), not the deck script. The
   archived script differs from the repository's copy, and each reference's environment would need to be rebuilt. Each tightened deck
   differs from its archived deck in ResidualTol only (T8b). Each chain runs in a fresh directory, so each later phase reads its tightened
   predecessor's press (T8f). The summary is rebuilt with the script's own series logic (bit-equal on the archive, 13-2). **Limit:** the
   archived decks ran on the executable of their time; the chains run on the current one (bound in the manifest).
3. **A0a's frozen schema** (§12-1): G2's `m44_*` arrays are excluded; the M49 exports are dropped only inside M49 records (M47's own
   `capture_m3` stays; T7f); the ledger's wall time is exempt (W4b-2v). In the stream header, the caller's prereg, arm and change, the
   creation time and `settings.stop.wall_cap_s` are exempt. G2 ran with a soft wall cap; W4b-3's deadline is the process group's
   **(interpretation)**. A0a's header carries G2's `window` and `contact_override` keys so that the rest of the header can match.
4. **The meter record keeps W4b-2g's format**, so that A0a's meter identity applies W4b-2g §11-3 unchanged. The per-piece link and the
   sink report are in a separate record (`W4b3_link_<run>`).
5. **A0b's gates** are W4b-2v's acceptance on its own schedule (A1–A10 with A5′ carry-aware), the M49 piece checks and link, the meter's
   per-piece link and the frozen population. W4b-2g's I1 (W4b-2d's D4 manifest with Z4′) reads through W4b-2u's `_part_u`, which builds
   the 80-chunk dense evidence; the second review advised against that wrapper. So I1 is not applied to A0b **(interpretation)**.
6. **The drywell's books:** the coupler does not archive a full drywell's routed excess. The identity (storage change = junction transfer −
   wall exchange) is exact (≤ 1e-12 m³) on every chunk that ends below V_max. On a chunk that ends full, the routed excess is reported by
   difference and must be ≥ 0.
7. **A failure inside a run:** a `RuntimeError` or a ParFlow abort (`SystemExit` from pftools) inside `run_coupled` or `pair` is the
   model's own failure. It is recorded as "infeasible" and S1 fails; the sequence continues (W4b-2j's convention). Any other exception is a
   stage crash: recorded, raised, and the sequence stops for Arik's call **(interpretation of §3.3 S1 and §12-6)**.
8. **R_RC > R_FO** is one criterion over four cases. Its outcome is the first of (not readable, chunk-sensitive, numerically unresolved,
   fail, pass) among the four cases' outcomes; the four are reported **(interpretation)**.
9. **V8's books per criterion:** each V8 criterion needs every decision window of its run ((0, 0.5), (0.5, 1.0), (0, 1.1) d) within
   3.4615e-4 m³, and the blocked gain also (0, t_max) **(interpretation of §11-3's window list)**.
10. **The matched control:** its books over (0, t_end) use the rung's tolerance; it is complete when it has one row per coupled chunk and
    ends at the coupled run's end.
11. **P3's wall per chunk** is the coupled run's own `wall_s` over its chunks (without the control, §11-8).
12. **Reported, not gated:** the event budgets per storm, gap and recession window (W4b-2's `gap_budget`); the exchange gap per decision
    window; A4's meter values at the FO window's endpoints only where they exist.
13. **T9's fixture** was generated once at `02a0fdb` (47be373^) from a temporary worktree (removed). Its command and sha256 (`e9c797dc...`)
    are in `network/tests/fixtures/w4b3_T9_ck_pre_m49.json`. The current coupler reproduces every checkpoint key for key (T9).

## 14. Deviations after B

### 14-1 Attempt 1 stopped at A2: the M40 checkpoint reader on RC (2026-12-01; Arik's call "Repair, fresh attempt")

**What happened.** Attempt 1 (the archive `~/parflow-runs/w4b3/`; B passed on 2026-11-30 at `440a410`) ran on AC, in order: A0a, its meter,
A0b, its meter, A4, its meter, then A2. A2's coupled run and its matched control ended. Then the child crashed while it built A2's record:
`w4b2i._ck_states` raised `KeyError: 'n_steps'`. `W4b3_A2.json` is the crash record ("error: the child exited 1 without a record"). A3
refused (§11-8), and the sequence stopped.

**The cause.** On RC, the drywell segment (sid 20) has a cylindrical `PlanarStack` sub-model (`coupler.py:560-581`). Its checkpoint state
(`planar_stack.py:70-73`) has no step counters (`n_steps`, `n_fail`, `dt`). W4b-2i's `_ck_states` reads the three counters of every
sub-model in every checkpoint. M40 books no row for the drywell segment: on A2's archive, all 53 chunks of segment 20 are NaN in both
models. `m40_reconcile` already treats an absent state as "no row expected". The defect is mine: no test ran the child's record readers on
an RC checkpoint. W4b-2c's RC archive (`K_rc`, used by T10i) has no M40 arrays, so its reader never reaches the checkpoints.

**The repair (tests first).** W4b-3 gets its own M40 reader, `w4b3.m40_of`. It equals W4b-2i's `m40_of` (without a reference archive),
except one rule: a sub-model state without the three counters is absent. The reconciliation is unchanged, so a booked M40 row for an
absent state is still a failure ("present"). `w4b2i.py` is not changed. The child's record uses the new reader for every run outside the
FO window (the FO window keeps W4b-2i's `_finish`, unchanged). The new tests are T11a–c in `network/tests/test_w4b3.py`.

**Attempt 2.** A new B at the repair commit, then the whole of stage A from A0a, in a fresh archive `~/parflow-runs/w4b3_a2/` (`--out`).
Every registered reading (SA, the allowance, the proceed table, the predictions) uses attempt 2's records only. Attempt 1's records stay
as written, and the record reports them. Attempt 1's native time (A0a 1,410 s, A0b 1,386 s, A4 2,605 s, A2 1,448 s with its control; about
1.9 h) is reported and is not counted in attempt 2's allowance. The commits between attempt 1's B and SA (this section, the tests and the
repair) follow from this deviation. Attempt 2's B binds them.

**Attempt 1's A2 archive, read after the crash** (read only, before attempt 2, with the repaired reader in a scratch process; not a
registered reading): the coupled run ended at t = 0.184016 d, short of the V4 window's 0.9 d, after three flagged chunks in a row (50–52,
the stop rule of §11-8; chunk 44 is also flagged). On this archive S1 and S2 fail. The network closure (8.3e-17 m³), C_sub, M47's books,
M49's audit, the drywell's books (largest residual 8.7e-17 m³) and the exchange gap (3.1e-14) pass. The coupled wall is 25.6 s per chunk.
Attempt 2 reruns A2 from the same inputs. Its reading is the registered one; this reading is reported beside it.

**The repair's build readings** (2026-12-01, before attempt 2's B): T11a–c failed before the code (T11c with attempt 1's `KeyError`) and
pass after it. The whole of `test_w4b3.py` passes (164 tests). On attempt 1's archives, the new reader reconciles A2 (2,120 checks, none
bad) and A4 (7,182 checks, none bad), and on A4 it equals the M40 that attempt 1's record holds from W4b-2i's reader.

### 14-2 Attempt 2's SA, E and S: three reader defects, a post hoc reading (2026-12-01; Arik's call "Post hoc repair")

**What happened.** Attempt 2 (`~/parflow-runs/w4b3_a2/`, B passed at `3714ae6`) ran every stage A record on AC, and SA wrote its reading:
A0 fails, V8 and V4 are "not run (screen)", P1 miss, P2 hit, P3 miss, P4 miss, P5 unscored, P6 hit. Then E crashed while it saved its
record, and S refused because E had not run. B2 refused as designed, because no rung proceeds.

**The three defects (mine).**
1. **A0a's natives and logs.** `v._id_natives` and `u._id_logs` take the deck names from `w4b2n._DECK`, which has no piece label. M49's decks
   are named with one (`c0000p0a0`, `c0000r1p0a0`, `c0076r3p1a0d2`). So both parts found 0 decks on both sides and failed on the empty set.
2. **A0a's meter.** W4b-2g's `meter_identity_g` removes `no_solve` from the new record only. Its reference then was D80's record, which has no
   such field. G2's record has the field, so the comparison reported `no_solve` unequal. The two values are equal: `{n: 0, all_ok: true, uses: []}`.
3. **E's record.** It stores `w2.V4_REF_R` and `w2.V4_REF_R_CTL`, whose keys are tuples (`('clay', 'dry')`). JSON cannot write them, so E
   fails on every path. No file was written.

A read-only check before this deviation (corrected readers in a scratch process; not a registered reading): A0a equals G2 on all seven parts,
with 639 decks and 639 step tables compared and the meter equal.

**The registered readings stand.** SA stays as written: A0 "fail" and P1 "miss". The registered E and S are recorded as "crashed, not
written". Neither is re-run.

**The post hoc reading (tests first, T12).**
- **The repairs, in `w4b3.py` only:** deck names with the piece label (`a0a_natives`, `a0a_logs`); `no_solve` checked as zero-use on the new
  record (W4b-2g §11-3) and on the reference when it has the field, then exempt on both sides (`a0a_meter`); every record key written as
  a string (`_skeys`). The registered code paths do not change.
- **PH, the post hoc binding (no model run):** the package tests and the cases suite; the source closure hashed before and after them; a new
  manifest, clean in git; and the source compared with B's manifest. Only three files can differ from B: the driver, `test_w4b3.py` and
  this prereg. The network suite is not run again, because its sources must be unchanged from B (their hashes), and B's suite result
  applies to them.
- **SA2, E2, S2:** SA's, E's and S's code with the repairs, bound to PH's manifest and head, and written once beside the registered records
  (`W4b3_SA2`, `W4b3_E2`, `W4b3_S2`). SA2 reads the same stage A records as SA.
