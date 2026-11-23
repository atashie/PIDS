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

**Status:** DRAFT FOR REVIEW when committed. The order: this registration, a Codex prereg review, the amendments, Arik's call, the
build (tests first), stage A, stage A's reading, stage B (only where §4 allows it), the readings, the record, Codex's landed review,
Arik's call.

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
