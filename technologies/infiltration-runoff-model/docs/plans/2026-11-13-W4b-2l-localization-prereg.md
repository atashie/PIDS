# W4b-2l pre-registration — the localization of the coupling-led change at C′, from the W4b-2u archive

**Date:** 2026-11-13, registered before any build or run.

**Parent:** the W4b-2u record (`validation/sanity/W4b-2u_coupling_interval__2026-11-12.md`) §11.4–§11.6 and §11.2 item 11; Codex's
landed W4b-2u review (`validation/sanity/W4b-2u_critical_review__2026-11-12.md`, untracked) §10–§12 and §14; the W4b-2u prereg §8-9.

**Registered on Arik's** "integrate the review then proceed" (2026-11-13). The order was laid out before: this registration, then a
Codex review of it, then the build and the run. W4b-2u's reading is "too coarse, no trend: localize first; no schedule chosen". This
package does the localization. It chooses no schedule and no method.

**Status:** FINAL when committed. Deviations go in §11 before the affected gate or reading is evaluated. **LANDED 2026-11-13** (record `validation/sanity/W4b-2l_localization__2026-11-13.md`; attempt 2 after §11-2, Arik's call): registered "mixed" -- L_HC's supply is timing-led at 49 of 49 read storm boundaries, but only 31 are storage-consistent (33 needed): during the first wetting (14-31) the exchange takes the timing water; complete; "no method-directed step"; P3 and P5 miss, the others hit. **Codex's landed review integrated 2026-11-13** (record §13): accept with corrections -- the numbers, "mixed" and the misses reproduce; the binding inventory (the configuration's reads escaped the hook), the completeness check, the half-boundary validation, the fine windows and the stage-path tests fall short of §12; P7 hits on its registered population (49 of 62), not the 45 of 58 that my code used; a timing candidate is not justified. **Amended 2026-11-13, before the build,** on Codex's prereg review (§12): the supply label named as such and a storage label added; the cumulative and window readings separated; the drain rule with its conditions, Z4 an interpretation gate; spill/return an applicability gate (my extension had the wrong signs); Z completed (inventory, initial state, state prefixes, recomposition); R_h's half boundaries as states only; F5's pond corrected; exact floors and the linear depth; G's frozen supplement hash and full input inventory; the decision in four fields with completeness and the named peak rows; prediction clauses and novelty; tests T13–T20; the events and qualifiers carried; costs and conduct.

**Label.** W4b-2l ("the localization").

**Units.** As W4b-2u: τ is W4b-2q's comparison tolerance, b = τ/9 per OBS item. Times are in d, volumes in L (the archive stores m³;
1 L = 1e-3 m³). A clock value written as an integer n is n × 1e-06 d.

## The questions

At C′'s inner-step ceilings, halving the coupling interval (C → H) moves the named observables by up to 24.9 b (depth row 18). The
change is coupling-led: the restart-only arm R_h reproduces almost none of it (R_h − C at most 0.033 b). W4b-2u measured one candidate
mechanism: at parent chunk 74's start, the capture that the host has already removed but the network has not yet received ("in
transit") is 9.89 L on C and R_h, 0.47 L on H and 0 on Q. It did not show the pathway.

1. **The pathway.** Through which book does H − C enter the network's storage: the delivery timing (the water on its way: waiting in
   the sump pond, or captured and in transit), the amount of water that reaches the sumps, or the losses (the exchange into the host
   soil, the outlet)? At every common parent boundary, in the steady storm, and at the boundaries of W4b-2u's largest differences.
2. **The source of an arrival difference.** When the water that reaches the sumps differs, where in the host does the difference come
   from: the host soil (net of the network's exchange), the surface water off the sump cells, the runoff, or the residual?
3. **The windows.** Do the windows where W4b-2u's dense ratios reverse carry a different pathway than the storm? The windows are the
   halved chunks 62 and 68 with their successors, the rain-off and dry-out (73–75), and chunk 32, reported apart.
4. **Half → quarter.** Does Q − H take the same pathway as H − C?

## The comparisons

| name | X − Y | role |
|---|---|---|
| **L_HC** | H − C_id | the main comparison (W4b-2u's S_HC) |
| **L_HR** | H − R_h | the exchange cadence alone (the same host chain, F4 of W4b-2u) |
| **L_RC** | R_h − C_id | the restarts alone (the control: it must be small) |
| **L_QH** | Q − H | half → quarter (W4b-2u's S_QH) |
| **L_QC** | Q − C_id | reported |
| **L_KQ**, **L_TQ** | Q_K − Q, Q_T − Q | the inner-step and tolerance references at Q; reported, never labelled |

C_id is C′ (bit-identical to H32′, W4b-2u gate I2). Every comparison reads the parent boundaries p = 0, …, 80 (the 81 K_fo boundaries).
Arm A's fine index at boundary p is i = p · m_A, with m_A = 1 (C_id, R_h), 2 (H) and 4 (Q, Q_K, Q_T).

**Not in this package:** any native run, replay or meter; a change to the coupler, the host, the ladder or any run-path code; a schedule
or a coupling method; a carry floor, an inner refinement or a tolerance change (each is a separate intervention with its own comparison,
W4b-2u record §11.6); a new reading of the interface classes (i)–(iv), P, T_c or X_c beyond the values that E already holds; a reading inside a chunk (the
coupled files hold the host's pond at boundaries only).

**Archive:** `~/parflow-runs/w4b2l/` (fresh). Read only: `~/parflow-runs/w4b2u/` (the six arm directories, the records `W4b2u_*.json`
and the meters), through the W4b-2u readers.

## 0. Facts read at registration (NOT predictions)

- **F1. The archive.** Each arm directory holds `coupled.npz` (per fine chunk: `times`, `V_seg` (19 rows), `network_inflow`,
  `seg_wet`, `seg_dry`, `exchange_rate`, `link_vol` (18 links), `outlet_vol`, `spill`, `return_seg`, `pond_sump`, the host `rows`, and
  `m43_t`/`m43_V`, the network's booked path inside each chunk), and one checkpoint per fine boundary (`checkpoints/c{j+1:04d}.npz` at
  fine boundary j; with `removed_prev` per segment, `q_hat` per sump cell, `V`, and the host state). Counts: C_id and R_h 80 chunks, 81
  checkpoints, 3,280 network samples; H 160, 161, 3,360; Q and Q_T 320, 321, 3,520; Q_K 320, 321, 6,720. R_h also holds `piece_rows`.
- **F2. The scheme, from the coupler (`coupler.py` `run`, `_host_step`, `_readback`).** **[Amended 2026-11-13 by §12-3]** The W4b ladder sets `drain_q_hat_weight` = 0
  (`w4b_ladder.py:1114`), so each sump cell's drain request in chunk k is its pond at the chunk's start divided by dt, capped by the
  segment's capacity. The read-back books what the drain took (the host's removal from the pond plus the rain on the sump cell that
  the drain took first) as the next chunk's `removed_prev`. In chunk k + 1 the network receives `removed_prev` at a uniform rate. So
  water that reaches a sump cell during chunk k − 1 waits in the sump pond until chunk k's start, is drained during chunk k, and is
  in transit (in neither the host nor the network) until chunk k + 1 delivers it.
- **F3. The identities close on C_id** (read on 2026-11-13, C_id only, before this registration; no comparison was computed):
  - per chunk and per row, V_r(k+1) − V_r(k) = removed_prev_r(k) − (seg_wet + seg_dry)_r · dt + link_vol_{r−1} − link_vol_r − δ_{r,18}
    · outlet_vol: largest error 4.5e-14 m³ over 80 chunks × 19 rows (links run downstream; the outlet leaves row 18);
  - the capture booked at boundary k + 1 equals the host's removal −`deviation_in` of chunk k: largest error 1.7e-18 m³;
  - `source_booked` − `source_in` = `deviation_in` per chunk (ParFlow booked what was requested): largest error 5.2e-18 m³;
  - the host's exchange source `source_in` equals the network's `exchange_rate` · dt per chunk: largest error 2.0e-16 m³;
  - the drain law: the capture of chunk k equals the sum over the 19 sump cells of the pond at chunk k's start × the cell area
    (0.05 m²): largest error 1.7e-18 m³ (the capacity cap never binds on C_id). One sump cell belongs to each segment;
  - the delivered rows sum to `network_inflow` per chunk: largest error 3.5e-18 m³; the cumulative Σ `dPond` equals the checkpoint's
    whole-domain pond × area: largest error 6.5e-19 m³ (the start pond is 0); each checkpoint's `t` equals `times[j]` exactly.
  - My first draft of this registration took the capture as a fixed rate (`q_hat`) × dt. That is wrong for this archive: at chunk 69
    it gives twice the removal. The check above replaced it before the commit.
  Spill and return are zero on every chunk of all six arms, and no arm reports a full network.
- **F4. The forcing.** The base rain is constant at 0.5 m/d from 0 to 0.249984 d (boundary 73) and zero after. Chunks 62 and 68
  (0.001736 d) are K_fo's own interface-loop halvings, not forcing switches (W4b-2u record §11.2 item 11, a correction).
- **F5. The supplement** **[Amended 2026-11-13 by §12-7]** (`W4b2u_review.json`, 2026-11-13 09:44, bound to B5; complete, no open audit; W4b-2u record §11.4). The largest
  H − C differences of single books at the 81 boundaries: the water in transit 9.426 L (boundary 74), the delivered water 11.317 L
  (74), the whole domain's pond 5.027 L (70), the outlet 7.109 L (74), the exchange 3.958 L (63), the host storage 2.824 L (52), the
  runoff 0.057 L (63), the residual 0.019 L (80). R_h − C is below 0.02 L in every book. Q − H is about half of H − C. At H's half
  boundaries against R_h, the sump pond differs by up to 4.98 L. These are single-book maxima: they give no decomposition, no label and
  no arrival source. I read them, and this stage's dry run on 2026-11-12, before I wrote the predictions. P2 and P8 are informed by
  them, so they are weak tests.
- **F5a. What I did not read** **[Amended 2026-11-13 by §12-11]** before the registration: any H − C, Q − H or H − R_h term at a single boundary, the supplement's
  rows 72–77, and any label.
- **F6. The OBS endpoints** are the parent boundaries 24, 36, 48, 60, 73, 76, 78 and 80. W4b-2u's largest differences: S_HC's OBS
  maximum at boundary 48 (0.166656 d, depth row 18) and its dense maximum at boundary 44 (0.152768 d, depth row 18); S_QH's OBS maximum
  at boundary 60 (0.208320 d, outlet (iv) out) and its dense maximum at boundary 74 (0.254050 d, depth row 8) (Codex's review §10).
- **F7. The floors** (W4b-2u F10): b_f = 0.2222 L for a total (the V_F total's floor b) and b_r = 0.01111 L for a row (a V_F row's floor
  b).
- **F8. What is not metered.** The outlet and the host's pond inside a chunk (only chunk totals and boundary states are in the coupled
  files), and the overland flow into the sump cells by itself (this package reads the arrival as captured + waiting, §2).

## 1. Stages and order

1. **B** (`W4b2l_B.json`): the new test file and `network/tests/test_w4b2u.py` (the driver imports the W4b-2u readers), then the
   manifest: the source closure (the new driver, `w4b2u.py` and their imports, this prereg) clean in git, and the hashes. Nothing later
   runs unless B passes.
2. **G** (`W4b2l_G.json`, the binding): **[Amended 2026-11-13 by §12-9]** `W4b2u_B5.json` reads "all pass"; `W4b2u_review.json` exists; the directory digests of the six
   arm directories and the hashes of `W4b2u_E.json` and `W4b2u_review.json` equal what the review stage recorded. Each read input is
   hashed into G.
3. **Z** (`W4b2l_Z.json`, the identities, per arm; §3).
4. **L** (`W4b2l_L.json`, the localization; §2 and §4).
5. **S** (`W4b2l_summary.json`): the decision (§5), the predictions scored (§6), the reconciliation with every eligibility record.
6. Then Codex's landed review, and Arik's call.

No stage rewrites a written JSON. A failed stage is followed by a logged deviation (§11) before any rerun.

## 2. The books (per arm, cumulative from t = 0 to the boundary)

For arm A at parent boundary p (fine index i), in L, per row r = 0, …, 18 and in total (Σ_r):
- **V_r(p):** `V_seg[i, r]`.
- **Pend_r(p), the water in transit:** `removed_prev[r]` at fine checkpoint i (the capture of fine chunk i − 1). Pend_r(0) = 0.
- **Cap_r(p), the captured water:** Σ_{j=1..i} `removed_prev[r]` at fine checkpoint j.
- **Del_r(p), the delivered water:** Σ_{j=0..i−1} `removed_prev[r]` at checkpoint j = Cap_r(p) − Pend_r(p).
- **Ex_r(p), the exchange into the host soil:** Σ_{j<i} (`seg_wet` + `seg_dry`)[j+1, r] · dt_j.
- **L_r(p), the net routing into row r:** Σ_{j<i} (`link_vol`[j+1, r−1] − `link_vol`[j+1, r]), with the missing links taken as 0.
- **Out(p):** Σ_{j<i} `outlet_vol`[j+1], from row 18. **Sp(p), Ret_r(p):** the spill and the return (zero on this archive, F3). **[Amended 2026-11-13 by §12-4]**
- **W_r(p), the water waiting in the sump pond:** the pond of segment r's sump cell at fine checkpoint i × the cell area. W_r(p) is the
  capture of fine chunk i (F3, the drain law), so it is the next water on its way.
- **The host books** (from the rows, aggregated per chunk on R_h): Rain(p) = Σ (`net_top_in` − `deviation_in`); the host's removal
  Cap_h(p) = −Σ `deviation_in`; the shortfall Sh(p) = Cap_h(p) − Cap(p) (zero on C_id, F3); the exchange source X(p) = Σ `source_in`;
  the booked source B(p) = Σ `source_booked`; the host storage S(p) = Σ (`dS` + `dS_ss`); the pond P(p) = Σ `dPond`, the change of the
  whole domain's pond; the runoff R(p) = Σ `overland_out`; the residual Res(p) = Σ `resid_ss`. The identity of the ledger row gives
  Cap_h = Rain + X − S − P − R − Res. The sump soil (`sump_soil`, `dS_sump_soil`) and the saturation are reported.

The network's identity per row: **[Amended 2026-11-13 by §12-4]** V_r(p) − V_r(0) = Del_r(p) − Ex_r(p) + L_r(p) − δ_{r,18} · Out(p) + Ret_r(p) (and − Sp(p) in total).

**The difference terms** of a comparison X − Y at boundary p, with Δ = X − Y:
- ΔV = ΔDel − ΔEx + ΔL − ΔOut (+ ΔRet − ΔSp), and ΔDel = ΔCap − ΔPend;
- the **delivery timing** u = −Δ(Pend + W), the difference of the water on its way (waiting in the sump pond, or in transit), with
  its sign reversed;
- the **arrival amount** c = Δ(Cap + W), the difference of the water that has reached the sumps (captured, or waiting);
- the supply D = u + c = ΔDel. Rows: u_r = −Δ(Pend_r + W_r), c_r = Δ(Cap_r + W_r), the routing l_r = ΔL_r, and D_r = u_r + c_r + l_r;
- the **arrival source** (totals only): c = a_S + a_O + a_R + a_Res + a_Sh, with a_S = −(ΔS − ΔX) (the host storage beyond the
  network's exchange), a_O = −Δ(P − W) (the surface water off the sump cells), a_R = −ΔR, a_Res = −ΔRes and a_Sh = −ΔSh. Rain is
  equal on both arms (gate Z3), so it does not enter.

**The windows:** W_32 = parent 32 (boundaries 32–33); W_A = parents 62–64 (boundaries 62–65); W_B = parents 68–70 (68–71); W_C =
parents 73–75 (73–76). A window's terms are the increments from its first to its last boundary (δx = Δx(last) − Δx(first)).

**The storm set:** **[Amended 2026-11-13 by §12-2]** S = {1, …, 72} without {32, 33}, {62, …, 65} and {68, …, 71} (62 boundaries, all under constant rain, outside the
windows).

**The common fine boundaries** (reported; the windows read them in full): **[Amended 2026-11-13 by §12-6]**
- **L_QH** at all 161 of H's fine boundaries (Q's boundaries 2j). Every book above exists there on both arms.
- **L_HR at the 80 half boundaries:** H at its fine boundary 2p + 1 against R_h at t_p + d0 (d0 = floor(ΔK_p / 2) µd). On R_h at the
  half, the water on its way is the part of Pend_R(p) not yet delivered, Pend_R(p) · (ΔK_p − d0)/ΔK_p (the delivery is uniform), plus
  piece 0's removal (captured, not yet booked; from `piece_rows`), plus the sump pond at the half (piece 0's output pressure). R_h's
  network volume at the half is the `m43` sample nearest t_p + d0 (within 0.5 µd, W4b-2u F2). The other host quantities at the half are
  the supplement's piece-0 readings.
- L_HC has the parent boundaries only (C has no finer boundary). L_HR's half boundaries stand in for them only as far as L_RC is small.

## 3. The gates

- **B:** as §1. **G:** as §1. Each fails closed: a missing or unreadable input is a failure, not a pass.
- **Z0, the indices:** each checkpoint's `t` equals the archived `times[j]` within 1e-12 d; the fine boundary i = p · m_A is at the
  parent boundary's time within 1e-12 d.
- **Z1, the network identity:** **[Amended 2026-11-13 by §12-4]** per fine chunk and per row, error ≤ 1e-12 m³; cumulative at every parent boundary, ≤ 1e-10 m³; the
  total of the delivered rows equals `network_inflow` per chunk within 1e-12 m³. A chunk with a nonzero spill or return is checked on
  the total only, and its rows are "unread (spill or return)".
- **Z2, the host's booking:** per fine chunk, `source_booked` − `source_in` equals `deviation_in` within 1e-12 m³ (ParFlow booked the
  requested sources and drain).
- **Z3, the host:** the exchange source equals the network's exchange per chunk within 1e-12 m³; each row's recorded residual equals
  its identity within 1e-12 m³; the cumulative Σ `dPond` equals the checkpoint's whole-domain pond × area minus its start value within
  1e-10 m³ at every boundary; Rain(p) of the two arms of each comparison agrees within 1e-12 m³ at every boundary.
- **Z4, the drain law (reported, not a gate):** **[Amended 2026-11-13 by §12-3]** per fine chunk, the booked capture against the sump ponds at the chunk's start, and
  the shortfall Sh against the host's removal. A nonzero Sh or a binding capacity cap is a finding, and it enters the arrival source
  as a_Sh.
- On R_h, Z1–Z3 run on the aggregated rows and on the piece rows.

Z is per arm. A comparison is read only when both of its arms pass Z0–Z3. **[Amended 2026-11-13 by §12-5]** Otherwise it is "incomplete (Z: arm, gate)". Every
tolerance is at least 20 times C_id's measured error (F3).

## 4. The labels (registered)

**4.1 The supply label of a total** **[Amended 2026-11-13 by §12-1]** (at a boundary, or a window's increments), with b_f (F7):
1. |D| < b_f and |ΔV| < b_f: **"below the floor"**.
2. |D| < b_f ≤ |ΔV|: **"loss-led"** (the supply agrees; the losses carry the change).
3. Otherwise: **"timing-led"** if 3|u| ≥ 2(|u| + |c|) and u · D > 0; **"arrival-led"** if 3|c| ≥ 2(|u| + |c|) and c · D > 0; else
   **"mixed"**.

**4.2 The row label** **[Amended 2026-11-13 by §12-8]** (per row, b_r): the same steps with the three supply terms u_r, c_r, l_r and D_r = u_r + c_r + l_r: "below the
floor", "loss-led", "timing-led", "arrival-led", **"routing-led"** (3|l_r| ≥ 2(|u_r| + |c_r| + |l_r|) and l_r · D_r > 0), or "mixed".
A depth row takes its V_F row's label only if the build shows that the depth of a row is a strictly increasing function of the row's
volume at the OBS endpoints (E's values, one curve per row over the six arms). Otherwise the depth rows are reported without a label.

**4.3 The arrival source** **[Amended 2026-11-13 by §12-10]** (totals, only where |c| ≥ b_f): **"residual-limited"** if 3|a_Res| ≥ |c| (this takes precedence); else
**"host-soil-led"**, **"surface-led"**, **"runoff-led"** or **"shortfall-led"** when 3|a_x| ≥ 2(|a_S| + |a_O| + |a_R| + |a_Sh|) and
a_x · c > 0; else **"mixed"**.

**4.4 The loss split** **[Amended 2026-11-13 by §12-1]** (reported, no label): ΔEx and ΔOut as shares of |ΔEx| + |ΔOut|, and the retained share ΔV / D.

**4.5 The OBS mapping** **[Amended 2026-11-13 by §12-8]** (reported): for each OBS exceedance of S_HC and S_QH at b that is a V_F total or row, or a depth row or mean,
the label of that total or row at that boundary; the counts by label. `W4b2u_review.json` keeps only the exceedance summaries, so L
recomputes the complete lists through W4b-2u's own comparison path, and their counts by part and observable must equal the summaries
(else the mapping is "unread (lists)"). The other OBS items
(P, the classes (i)–(iv), T_c, X_c) are listed with their counts and are not localized here.

## 5. The decision (precedence: the first matching row) **[Amended 2026-11-13 by §12-10]**

1. B fails: **"not run"**.
2. G fails: **"not current (binding)"**.
3. L_HC is "incomplete (Z …)": **"incomplete"**.
4. Otherwise, on L_HC, with S_read = the boundaries of S that are not "below the floor" (if fewer than 10: "incomplete (too few read
   boundaries)"):
   - **"delivery timing"**: at least 2/3 of S_read are timing-led, and both peak boundaries 44 and 48 are timing-led;
   - **"arrival amount"**: at least 2/3 of S_read are arrival-led, and both peaks are arrival-led;
   - **"loss path"**: at least 2/3 of S_read are loss-led;
   - else **"mixed"**.

The row is qualified by:
- L_QH's reading on the same rule (with its peak boundary 60);
- the four windows' labels for L_HC and L_QH, and whether any window's label differs from the storm's majority label;
- L_RC's largest terms (the control);
- the arrival-source labels where they are read;
- Z4's drain-law findings.

**The next step for each row** (each is Arik's call; this package chooses none):
- "delivery timing": a registration of a candidate that changes the delivery timing (for example, the capture delivered inside its own
  chunk, or a drain that does not wait for the next chunk's start). It must define the time ownership, the conservative booking, the
  capture known only after the host solve, the rollback, the convergence and the control comparisons (W4b-2u record §11.6). The split
  of u into the sump-pond wait and the transit (reported) shows which of the two waits carries it.
- "arrival amount": a localization of the arrival at the sumps (the host soil, the surface water) before any method.
- "loss path": the exchange or the outlet response, at the windows.
- "mixed": a reading inside the chunks, or an end to the coupling-interval line.

## 6. Predictions (registered; separate from the readings) **[Amended 2026-11-13 by §12-11]**

Each prediction is scored by its clauses. A prediction whose gate is not read is "unscored", not a miss.
- **P1.** Z0–Z3 pass on all six arms, and Z4 finds no shortfall and no binding cap on any arm. (Clauses: Z0, Z1, Z2, Z3, Z4.)
- **P2.** L_RC: |ΔV|, |ΔPend|, |ΔW|, |ΔCap|, |ΔEx| and |ΔOut| (totals) are below 0.02 L at every parent boundary.
- **P3.** L_HC reads "delivery timing". (Clauses: the 2/3 storm share; boundary 44; boundary 48.)
- **P4.** L_QH is timing-led at ≥ 2/3 of its S_read and at boundary 60.
- **P5.** At least one of W_A and W_B has an L_HC window label other than "timing-led".
- **P6.** Where the arrival source is read on L_HC (boundaries and windows), it is "host-soil-led" in ≥ 2/3 of the read cases.
  (Unscored if no case is read.)
- **P7.** At ≥ 2/3 of the half boundaries of the parents in S, R_h holds more water on its way than H by more than b_f.
- **P8.** On L_HC, at ≥ 2/3 of S_read, the sump-pond wait carries at least 1/3 of u: −ΔW has u's sign and |ΔW| ≥ |u|/3 (the
  host-side wait is not negligible).

## 7. The tests (written before the code) **[Amended 2026-11-13 by §12-12]**

The tests use synthetic archives with the real schema (F1) and run them through the complete stage paths (G, Z, L, S), not helpers only
(Codex's W4b-2u review §13).
- **T1:** a synthetic pair whose only difference is the waits (a coarser cadence: the sump-pond wait and the transit) reads
  "timing-led" at every storm boundary and "delivery timing" in S.
- **T2:** a synthetic pair whose only difference is an arrival taken by the host soil reads "arrival-led" and "host-soil-led"; one
  taken by the runoff reads "runoff-led".
- **T3:** a pair with equal supply and a changed outlet reads "loss-led".
- **T4:** the thresholds: exactly 2/3 is led; a sign disagreement is "mixed"; |D| exactly b_f is above the floor.
- **T5:** the row label, with routing-led; the depth-row rule, both branches.
- **T6:** each of Z0–Z3 fails on a perturbed archive (a moved checkpoint time; one row's volume moved by 1e-10 m³; a booked source
  moved by 1e-10 m³; a pond moved by 1e-9 m³; a rain moved by 1e-10 m³), and the comparison reads "incomplete (Z …)". A shortfall
  (Z4) leaves the reading in place and enters a_Sh.
- **T7:** R_h's piece rows: the aggregated and the piece identities; the water on its way at the half, for an even and an odd ΔK_p.
- **T8:** G: a changed digest, a missing `W4b2u_B5.json` and a failed B5 each fail G; S then reads "not current (binding)".
- **T9:** missing evidence is missing: an unread comparison, too few read boundaries, an absent window.
- **T10:** S's decision rows in precedence order, and the reconciliation with the eligibility records.
- **T11:** the predictions' clauses, including "unscored".
- **T12:** the common fine boundaries: L_QH at H's fine boundaries; L_HR at the half boundaries; the parent-only reading of L_HC.

## 8. Costs and conduct **[Amended 2026-11-13 by §12-14]**

- Archive only: no ParFlow run. B runs two test files (minutes). G, Z, L and S read about 1,300 checkpoints and six `coupled.npz`
  files (minutes; a few GB of memory at most).
- Read `pmset -g batt` before every stage. A launch on battery needs a logged deviation first and Arik's explicit authorization. Each
  stage runs under `caffeinate -s -i`, and its record holds the assertion read on behalf of its process.
- I do not edit a file of the source closure while B runs, and I make no commit between B and S (the later stages require B's git
  HEAD; W4b-2u prereg §8-9).
- The record goes to `validation/sanity/W4b-2l_localization__2026-11-1x.md`, with every reading tied to the JSON that holds it.

## 9. What comes out, and the decisions it feeds

The decision row (§5) with its qualifiers; the per-boundary and per-window books and labels for each comparison; the matched half
boundaries and the common fine boundaries; the OBS mapping; the predictions. Arik decides the next package (§5's next steps).

## 10. What this package carries (W4b-2u record §11.6; Codex's W4b-2u review §14) **[Amended 2026-11-13 by §12-13]**

- W4b-2u's original gate I failure and both post-failure amendments (§8-5, §8-7); B4's failed manifest and B5 (§8-9).
- The corrected eligibility and binding rules (W4b-2u review §2).
- I_Q's dense limit at the dry-out (515 dense exceedances at b/3 in chunks 74–75): the inner steps at Q are not settled there.
- T_Q's scope: the tolerance screen holds at Q only; it does not verify ×0.0001 at Q_K or under another coupling method.
- The host residual grows with refinement (C −9.6, H −28.9, Q −46.6, Q_K −59.4, Q_T −1.7 mL). The labels read a_Res for this reason.
- The restart-only arm exists at the half only.
- The inherited acceptance qualifiers (W4b-2v, W4b-2z): "screened", not "qualified".
- "Too coarse" is tied to the named observables, budgets and configurations.

## 11. Deviations

**11-1. A scratch build check of the real reader paths before B (logged 2026-11-13, before it runs).** The toy archive of the tests cannot
exercise three real reader paths: W4b-2u's own comparison path for the OBS lists, R_h's real piece-0 output files, and E's real depth
values. Before B, I run on the real archive, into the session scratchpad (not `~/parflow-runs/w4b2l/`): `load_arm` and `z_arm` on the six
arms, `pair_check` on the seven comparisons, `half_boundaries`, `obs_lists_real` with `depth_check`, and the comparison of the recomputed
exceedance summaries with the supplement's. The check prints only completion and gate flags (each arm's Z, Z4 and Z5; each pair; the half
boundaries' read flag and reasons; the lists' match; the depth check's pass and largest error). It computes no comparison term, no label
and no decision (`read_comparison` and `obs_mapping` do not run). A reader defect that it finds is fixed with a test first, before B. No
reading uses its output.

**11-2. L refuses on an input that G did not bind: my implementation defect (logged 2026-11-13 after L refused, before any
continuation; a continuation is a post-failure amendment and waits for Arik's call).**
- **What ran.** B (12:03–12:05, on AC: 79 tests pass, the manifest clean, 58 source files, 14,489 inputs), G (pass: 32 inputs checked by
  the supplement's inventory, 14,179 by the directory digests, 277 by B5's manifest; one bound at G only, the supplement itself, which
  holds no hash of itself and is bound by §12-9's frozen sha256) and Z (all six arms pass Z0–Z3, Z4 and Z5; all seven pairs pass) are
  written.
- **What failed.** L refused before it wrote any record: "1 not bound at G (/usr/share/zoneinfo/UTC)". No L output exists, and I read no
  term and no label.
- **The cause.** The half-boundary reader imports `parflow.tools.io`. Its `dateutil` dependency opens the system timezone file when it is
  imported. B's dry read noted R_h's piece-0 files but did not read them, so the import did not happen under its hook. My read registry
  records every file that any library opens. §12-9 registers the archive inputs only: the arm directories, the W4b-2u records, the
  meters, and the archive inputs of `_compare` and `_twin_side`.
- **Arik's call (2026-11-13): "Fix, rerun as attempt 2".** A post-failure amendment of the implementation, not of a registered rule:
  1. The read registry binds only files under the archive root (the parent directory of the W4b-2u archive, `~/parflow-runs/`), as §12-9
     registers. A file outside the root that a library opens is not an input. A file inside the root that G did not bind still makes the
     stage refuse.
  2. B's dry read reads R_h's piece-0 files through the half-boundary reader, not only notes them.
  3. A stage that refuses or fails leaves a structured attempt record (`<record>_attempt_<time>.json`, §12-14).
  4. Attempt 2 writes new records: `W4b2l_B2`, `W4b2l_G2`, `W4b2l_Z2`, then `W4b2l_L` and `W4b2l_summary`. The first attempt's
     `W4b2l_B`, `W4b2l_G` and `W4b2l_Z` stay in the archive as historical records; no later stage reads them. The refused L's log is
     kept as `W4b2l_L_attempt1_refused.log`.
  Tests first: T21 (the root rule, both branches), T22 (attempt 2's records; the first attempt's records do not bind), T23 (the attempt
  record). The record of the package reports both attempts.

## 12. Amendments before the build (Codex's prereg review, 2026-11-13)

Codex reviewed this registration at `2a3ec45` (`validation/sanity/W4b-2l_prereg_critical_review__2026-11-13.md`, untracked): "Amend
before building. Retain the archive-only design." Each amendment below is registered before any build. The original text stays, with
dated markers. Where an amendment and the original text differ, the amendment governs.

### 12-1 The supply label named as such, and a storage label (review §1)

- §4.1's label is the **supply label**. It splits D = ΔDel. It does not say what carries ΔV.
- Its state "loss-led" is renamed **"supply flat"** (|D| < b_f ≤ |ΔV|). It is a threshold state, not a dominance. §5's row "loss
  path" becomes "supply flat".
- **A storage label (totals),** with the four signed terms u, c, e = −ΔEx and o = −ΔOut (ΔV = u + c + e + o exactly under Z5,
  §12-4): "below the floor" if |ΔV| < b_f; else **"timing-carried"**, **"arrival-carried"**, **"exchange-carried"** or
  **"outlet-carried"** if 3|x| ≥ 2(|u| + |c| + |e| + |o|) and x · ΔV > 0; else "mixed". Rows: the terms u_r, c_r, l_r, e_r (and o on
  row 18 only), with b_r; "routing-carried" is added.
- **Storage-consistent:** a boundary (or a row) is storage-consistent when D · ΔV > 0 and |ΔV| ≥ the floor.
- Undefined ratios are null with a reason: ΔV / D when D = 0; the loss shares when ΔEx = ΔOut = 0. ΔV / D is a signed ratio, not a
  fraction.
- §5 is a **supply localization**. It counts a boundary for "delivery timing" only when it is supply timing-led and storage-consistent
  (§12-10).

### 12-2 Cumulative and window readings (review §2)

- S is renamed **the constant-rain boundary set**. Constant rain does not mean a steady hydraulic state, and the window contributions
  stay in the later cumulative books.
- On S, L reports the parent-interval increments beside the cumulative terms, with both labels, and the share of intervals where both
  δu and δc are below the floor.
- Each window reports its entry and exit inventories (Pend, W, V), its trajectory through every common boundary inside it, the extrema
  of each term, and the endpoint increment.
- A difference between a cumulative and an incremental label is not by itself a mechanism change: a persistent timing offset gives δu
  near 0 over an interval. No next step is chosen from a cumulative majority alone (§12-10).
- The two-thirds counts are descriptive shares of correlated boundary readings, not independent confirmations.

### 12-3 The drain rule, with its conditions (review §3)

F2 is replaced by the booking sequence:
- In chunk k each sump cell's drain request is q_req = P_start / dt + β · q̂, with β = 0 (`w4b_ladder.py:1114`). The capacity cap
  (`_host_step`: the registered or the axial law, from the network state that the coupler passes) and the drain policy's scale then
  apply.
- The host's top flux is the rain minus the drain. The read-back books the capture as the host's removal plus the rain that the drain
  takes first. With the uncapped, unscaled β = 0 drain, the capture of chunk k equals P_start · A. The captured water is then not only
  the old pond water: it includes the rain taken first.
- The capture is booked as `removed_prev` at boundary k + 1 and delivered at a uniform rate in chunk k + 1. This is a discrete ownership
  and delivery rule. It does not measure the age of a parcel of water. The split of u into its sump-pond part and its transit part is
  a split of inventory differences, not of waiting times.
- **Sh** = Cap_h − Cap is a **removal-to-capture booking discrepancy**. Its numerical zero is |Sh| ≤ 1e-12 m³ per chunk.
  Cap_h = −Σ `deviation_in` is the drain's booked request, including the rain diverted into the capture. `host.removed` is assigned from
  the prescribed net flux, so it is not an independent measurement of the pond's depletion. A binding cap need not give a nonzero Sh:
  the request and the capture can fall together. §3's sentence that a binding cap enters a_Sh is withdrawn.
- **Z4 now gates an interpretation, not the decomposition:** on every booked iterate (`iterates.json`, `retained`), `host.scale_index`
  = 0 and no `host.cap_bound` entry is True; and per fine chunk the capture equals the sump pond at the chunk's start × A within
  1e-12 m³. If Z4 fails on an arm, the decomposition stays. The reading "W is the next chunk's capture", the split of u and the
  next-step eligibility (§12-10) are then withheld for the comparisons with that arm. (Codex's diagnostic: every retained chunk on all
  six arms has scale index 0 and no binding cap.)

### 12-4 Spill, return and a full network: an applicability gate (review §4)

`return_seg` is network overflow returned to the host: it leaves network storage. `spill` is sump water moved to another host cell: it
is not a network loss. My "+ ΔRet − ΔSp" terms and the fallback "checked on the total only" were wrong. Both are removed.
- **Z5 (applicability):** zero spill, zero return and no full network on every chunk of both arms of a comparison. All six arms
  satisfy it (F3; Codex's diagnostic). Otherwise the comparison is "incomplete (applicability)".
- Under Z5: ΔV = u + c − ΔEx − ΔOut (totals) and ΔV_r = u_r + c_r + l_r − ΔEx_r − δ_{r,18} ΔOut (rows), exactly.

### 12-5 The identity gates, completed (review §5)

Added to Z. Tolerances: per chunk 1e-12 m³, cumulative 1e-10 m³, unless stated.
- **Z0′, the inventory:** exactly the expected checkpoints (81, 161, 321), rows (80, 160, 320; R_h's 160 piece rows) and array shapes
  (F1); every value finite; chunk indices unique and in order; R_h's piece identities (chunk, piece) unique and complete.
- **Z0″, the initial state:** V(0) is zero on both arms; Pend(0) = 0; W(0) = 0; the whole-domain pond at t = 0 is 0.
- **Z1′:** each checkpoint's V equals `V_seg` at its boundary; W from the checkpoint's pond equals the coupled `pond_sump` (m³) at every
  boundary.
- **Z3′, the prefixes against the states,** from boundary 1 on (the checkpoint at t = 0 has no saturation): the cumulative
  Σ (`dS` + `dS_ss`) equals the change of `storage_of`(saturation) plus `specific_storage_change`(pressure, saturation) between the
  checkpoints; the cumulative `source_in`, `source_booked` and `overland_out` equal the change of the checkpoint's `source_total`,
  `source_booked` and `runoff_out`. (Read on C_id at this amendment: 4.4e-16 m³; 0, 0 and 0.)
- **Z6, the recomposition** per comparison and boundary, after the indexing and the unit conversion: |ΔV − (u + c − ΔEx − ΔOut)| ≤
  2e-10 m³ for the totals and for each row with its terms; |c − (a_S + a_O + a_R + a_Res + a_Sh + ΔRain)| ≤ 2e-10 m³, with the measured
  ΔRain kept in the record. The window identities likewise.
- The rain agreement is a pairwise subgate of each comparison (Z3c).
- The cumulative checks run at every boundary that L reads (parent, fine and half).
- These are integrity checks. The arrival-source split is an exact rearrangement of the books, not an independent measurement of
  causes.

### 12-6 R_h's half boundaries (review §6)

With α = d0 / ΔK_p (d0 = floor(ΔK_p / 2) µd), and under Z4:
- Cap_½ = Cap(p) + α · Pend(p+1); Del_½ = Del(p) + α · Pend(p); Pend_½ = (1 − α) · Pend(p) + α · Pend(p+1) (the part of the previous
  capture not yet delivered, plus piece 0's capture not yet supplied);
- W_½ from piece 0's output pressure: the pond max(p_top, 0) at the sump cells × A;
- the checks: −Σ piece 0's `deviation_in` equals α · Pend(p+1) within 1e-12 m³ (totals), and each aggregated row equals the sum of its
  pieces for every additive host field.

Z2 and the host parts of Z3 run on the pieces. Z1 runs on complete coupled chunks only, because the archive has no link or outlet
integrals per piece. So **L_HR at the half reports the states and the waiting inventory only** (V, Pend, W, Cap, Del and the host
states), with no network balance. V at the half is the M43 sample with the canonical identity (parent p, local sample N/2), with its
actual time and offset recorded (up to 0.5 µd, on six samples). L_HR at the halves is a comparison in its own right. It is **not** a
stand-in for L_HC: a small L_RC at the parent boundaries does not bound its host-pond difference at the halves. §2's last sentence on
the fine boundaries is withdrawn.

### 12-7 F5, corrected (review §7)

The supplement's `pond_L` sums the sump cells only (it is W), and its `storage_L` excludes the specific storage. So F5's "the whole
domain's pond 5.027 L" is the sump pond W: 5.026605 L at boundary 70. The whole-domain pond differs by 5.031904 L there, and the host
storage with `dS + dS_ss` differs by up to 2.824630 L at boundary 52 (Codex's diagnostics). The W4b-2u record §11.4 gets the same
correction with a dated marker. The supplement's quantities are inherited; §2's books are this package's own.

### 12-8 The floors, the depth and the OBS mapping (review §8)

- The code uses the exact floors b_f = 2/9 L and b_r = 0.1/9 L. They are detection conventions for the localization. Each OBS item
  keeps its own W4b-2u budget b beside the floor.
- The depth is d_r = V_r / (n_f · SEG_W · SEG_L) (`w4b2a.rep_depth`). The build checks this relation on E's values (Codex: within
  5.69e-14 mm). If it holds within 1e-9 mm on every arm, depth row r takes V_F row r's labels and the depth mean takes the total's
  labels; ties are allowed. Otherwise the depth items are reported without labels. §4.2's monotone-curve test is replaced.
- The recomputed exceedance lists are compared with the fields that `_exceed_summary` holds: the counts by part, the dense parents with
  their time ranges, the dense row sets and the dense maximum. The counts by observable are new outputs, with the complete key inventory
  and a uniqueness check.
- The output names the unmapped items. The mapping covers 240 of S_HC's 618 OBS exceedances (117 V_F, 123 depth) and 194 of S_QH's
  496 (95, 99) (Codex's diagnostic). The volume and depth entries describe the same change; they are not independent.

### 12-9 G, the binding (review §9)

- The completed supplement's hash is frozen here: `W4b2u_review.json`, sha256
  `19ebf8ae3be4ca4bc1d327c4923ea68d3547f7876c08b8af4320f8a24c7c41cf`. G verifies it, and every later stage verifies it again. §1's
  "the hash of `W4b2u_review.json` equals what the review stage recorded" is withdrawn (no such record exists).
- B freezes the complete expected read-input inventory. A dry read through the actual reader paths finds it: the six arm directories,
  the W4b-2u records, the meters, and every transitive input of `_compare` and `_twin_side` (the frozen keys, the budgets, the
  comparator archives). A missing entry fails.
- Each inherited input is compared with its recorded historical hash (the supplement's binding inventory and digests; W4b-2u B5's
  manifest), not with a hash computed when G starts. An input with no historical hash is named, hashed into G, and reported as "bound
  at G only".
- G requires the supplement's decision to be complete, every eligibility record True and no open audit, and it reconciles them with
  the producer records.
- Every stage after G verifies B's manifest, the git HEAD and the hashes of the inputs it reads again.
- A required input that is a symbolic link fails G.

### 12-10 The decision: four fields, with completeness and the named peaks (review §10)

S writes four separate fields:
1. **The L_HC reading:** "not read (…)", or the supply-localization row: "delivery timing", "arrival amount", "supply flat" (≥ 2/3 of
   S_read supply flat), "mixed", or "inadequate signal" (fewer than 10 read boundaries). "Delivery timing" now needs both:
   - ≥ 2/3 of S_read are supply timing-led and storage-consistent;
   - at the named peaks (depth row 18, that is V_F row 18, at boundaries 44 and 48): the total is supply timing-led and
     storage-consistent, and row 18's row label is "timing-led" or "routing-led" and storage-consistent on the row. (The row's extra
     water then comes from its own delivery timing or from the rows upstream, not from its own arrival.)
2. **The package's completeness:** complete only if every required output is read: L_QH, L_HR, L_RC, the four windows, the fine and
   half boundaries, the OBS mapping, the carried events (§12-13) and every Z gate. A missing output names itself. An unread qualifier
   does not erase a valid L_HC reading.
3. **The qualifiers:**
   - L_QH's reading on the same rule, with its peaks: at boundary 60, the outlet book (the outlet difference and the supply label; the
     outlet is a loss term, outside the storage mapping); at boundary 74, V_F row 8 on the row rule;
   - the windows, L_RC, the storage labels, the arrival-source labels and Z4.
4. **The next-step eligibility:** a timing candidate may be proposed for registration only if all of these hold:
   - L_HC reads "delivery timing" and the package is complete;
   - Z4 holds on C_id and H;
   - L_RC's terms are all below b_f at every parent boundary;
   - no named peak has a ΔV of the opposite sign to u.

   Otherwise the field reads "no method-directed step".

Wording: a_S is the host's storage balance after the exchange, not a soil process. X and Ex are the same transfer in the two books and
cancel in the combined balance. A two-thirds supply count does not make a remedy. The later candidate keeps the requirements of the
W4b-2u record §11.6.

### 12-11 The predictions: clauses, dependencies and novelty (review §11)

The original predictions stay as written. These clarifications govern their scoring:

| prediction | clauses | dependencies | novelty |
|---|---|---|---|
| P1 | each of Z0–Z6 per arm; Z4's scale, cap and Sh separately | none | C_id's closures and Codex's six-arm diagnostics were read before the build: a reproduction |
| P2 | each term at every parent boundary below 0.02 L | Z on C_id and R_h | a consistency forecast (informed by F5) |
| P3 | the 2/3 count (supply timing-led and storage-consistent); boundary 44 (total and row 18); boundary 48 (total and row 18), as §12-10 | Z on C_id and H; ≥ 10 read boundaries | new: supply dominance with storage consistency |
| P4 | the 2/3 count on L_QH; boundary 60 (total, supply label); **added by this amendment:** boundary 74, row 8 on the row rule | Z on H and Q | new; the added clause is marked as amended |
| P5 | **amended:** a window label above the floor and other than "timing-led" in W_A or W_B ("below the floor" no longer counts) | Z on C_id and H | new |
| P6 | the case inventory frozen at L: the S_read boundaries and the windows with \|c\| ≥ b_f; residual-limited cases stay in the denominator; boundaries and windows each ≥ 2/3, scored separately | Z on C_id and H | new |
| P7 | as written | Z on H and R_h; Z4 | a consistency forecast for the timing inventory (Codex's idealized steady-arrival calculation predicts it) |
| P8 | boundaries with u = 0 are excluded and counted; fewer than 10 read: unscored | Z on C_id and H; Z4 | a consistency forecast (informed by F5 and the scheme) |

An observed gate failure is a miss of the prediction about that gate. The clauses that depend on it are unscored. F5a now reads: "no
matched decomposition, and no label at a boundary, was read before the registration" (the single-book maxima and their boundaries were
read, F5).

### 12-12 The tests, extended (review §12)

T1–T12 stay. These are added. Each one goes through the complete stage paths with real-schema fixtures, with no mocked reader or
classifier:
- **T13:** missing, duplicate, reordered and nonfinite checkpoints, rows and pieces; a wrong initial state; a wrong row mapping; m³
  against L.
- **T14:** a timing-led supply with a loss-dominated, sign-reversing ΔV; a near-floor "supply flat" case; cancellation; zero
  denominators (null with a reason).
- **T15:** residual-limited precedence; a signed Sh; a binding cap with zero Sh; a scale index above 0; rain taken by the drain; a
  nonzero spill or return (Z5).
- **T16:** the complete 80/160/320 schedules; odd halves; M43 matched by canonical identity; an extra or missing sample; the time offset
  at the half.
- **T17:** a window whose changes cancel inside it; a persistent timing offset with a zero increment.
- **T18:** depth ties; the mean mapping; OBS budgets above the floors; complete list coverage; a count mismatch.
- **T19:** a missing or failed inherited eligibility; a changed meter or comparator input; a changed supplement; a missing inventory
  entry; an input changed after G.
- **T20:** a readable L_HC with an unread required qualifier; a prediction miss against its dependent unscored clauses; empty and
  insufficient populations; one failing fixture that reaches S's reconciliation.

The tests and the fixtures are in B's source closure. If a shared reader or a run-path file changes, B also runs the network and cases
suites.

### 12-13 The carry list, completed (review §13)

S's machine-readable output carries:
- **the events:** W4b-2u's located events against W‴ (`events_W3` in the supplement, bound by its hash) for each arm, with the brackets,
  the named depletions and the censoring states. The censoring changes are listed apart from the events within budget;
- **the qualifiers, as fields:**
  - I_Q's dry-out limit (parents 74–75) and T_Q's scope (Q only);
  - the residual growth: each arm's signed residual prefix and its absolute accumulation Σ|`resid_ss`| at every parent boundary;
  - the restart arm at the half only;
  - C′'s unchanged M41′ rule and ceilings (radial ΔK/128, host cap rnd(ΔK/32), network step ΔK/40, ×0.001);
  - the inherited acceptance qualifiers by name (W4b-2v: "screened, not qualified"; W4b-2z: the post-failure reader correction);
- **the saturation and sump-soil fields:** per comparison and boundary, the largest |Δ saturation| over the domain and over the sump
  columns, and Δ`sump_soil`.

### 12-14 Costs and conduct, corrected (review §14)

- The estimates, separately: B (the two test files, about 10 min); G (hashing the six arm directories, 173,759 files and about 7.1 GB,
  plus the inherited inputs: several minutes); L (1,286 checkpoints, 80 piece-0 pressure and saturation files, and the comparison
  reconstruction: minutes).
- Each stage records its command, its start and end times, the power and the caffeinate assertion, and a structured outcome on success,
  on an exception and on an early return. A stage refuses an existing output. A failed attempt is kept under its own name.
- A deviation that changes this prereg after B needs a new B attempt (B2, …) bound to the new git HEAD. No later stage uses the old
  manifest.

### 12-15 The order

This amended registration (committed) → the build (tests T1–T20 first, then the code) → B → G → Z → L → S → the record → Codex's
landed review → Arik's call.
