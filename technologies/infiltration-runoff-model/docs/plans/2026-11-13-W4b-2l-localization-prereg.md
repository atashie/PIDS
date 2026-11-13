# W4b-2l pre-registration — the localization of the coupling-led change at C′, from the W4b-2u archive

**Date:** 2026-11-13, registered before any build or run.

**Parent:** the W4b-2u record (`validation/sanity/W4b-2u_coupling_interval__2026-11-12.md`) §11.4–§11.6 and §11.2 item 11; Codex's
landed W4b-2u review (`validation/sanity/W4b-2u_critical_review__2026-11-12.md`, untracked) §10–§12 and §14; the W4b-2u prereg §8-9.

**Registered on Arik's** "integrate the review then proceed" (2026-11-13). The order was laid out before: this registration, then a
Codex review of it, then the build and the run. W4b-2u's reading is "too coarse, no trend: localize first; no schedule chosen". This
package does the localization. It chooses no schedule and no method.

**Status:** FINAL when committed. Deviations go in §11 before the affected gate or reading is evaluated.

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
- **F2. The scheme, from the coupler (`coupler.py` `run`, `_host_step`, `_readback`).** The W4b ladder sets `drain_q_hat_weight` = 0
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
- **F5. The supplement** (`W4b2u_review.json`, 2026-11-13 09:44, bound to B5; complete, no open audit; W4b-2u record §11.4). The largest
  H − C differences of single books at the 81 boundaries: the water in transit 9.426 L (boundary 74), the delivered water 11.317 L
  (74), the whole domain's pond 5.027 L (70), the outlet 7.109 L (74), the exchange 3.958 L (63), the host storage 2.824 L (52), the
  runoff 0.057 L (63), the residual 0.019 L (80). R_h − C is below 0.02 L in every book. Q − H is about half of H − C. At H's half
  boundaries against R_h, the sump pond differs by up to 4.98 L. These are single-book maxima: they give no decomposition, no label and
  no arrival source. I read them, and this stage's dry run on 2026-11-12, before I wrote the predictions. P2 and P8 are informed by
  them, so they are weak tests.
- **F5a. What I did not read** before the registration: any H − C, Q − H or H − R_h term at a single boundary, the supplement's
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
2. **G** (`W4b2l_G.json`, the binding): `W4b2u_B5.json` reads "all pass"; `W4b2u_review.json` exists; the directory digests of the six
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
- **Out(p):** Σ_{j<i} `outlet_vol`[j+1], from row 18. **Sp(p), Ret_r(p):** the spill and the return (zero on this archive, F3).
- **W_r(p), the water waiting in the sump pond:** the pond of segment r's sump cell at fine checkpoint i × the cell area. W_r(p) is the
  capture of fine chunk i (F3, the drain law), so it is the next water on its way.
- **The host books** (from the rows, aggregated per chunk on R_h): Rain(p) = Σ (`net_top_in` − `deviation_in`); the host's removal
  Cap_h(p) = −Σ `deviation_in`; the shortfall Sh(p) = Cap_h(p) − Cap(p) (zero on C_id, F3); the exchange source X(p) = Σ `source_in`;
  the booked source B(p) = Σ `source_booked`; the host storage S(p) = Σ (`dS` + `dS_ss`); the pond P(p) = Σ `dPond`, the change of the
  whole domain's pond; the runoff R(p) = Σ `overland_out`; the residual Res(p) = Σ `resid_ss`. The identity of the ledger row gives
  Cap_h = Rain + X − S − P − R − Res. The sump soil (`sump_soil`, `dS_sump_soil`) and the saturation are reported.

The network's identity per row: V_r(p) − V_r(0) = Del_r(p) − Ex_r(p) + L_r(p) − δ_{r,18} · Out(p) + Ret_r(p) (and − Sp(p) in total).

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

**The storm set:** S = {1, …, 72} without {32, 33}, {62, …, 65} and {68, …, 71} (62 boundaries, all under constant rain, outside the
windows).

**The common fine boundaries** (reported; the windows read them in full):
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
- **Z1, the network identity:** per fine chunk and per row, error ≤ 1e-12 m³; cumulative at every parent boundary, ≤ 1e-10 m³; the
  total of the delivered rows equals `network_inflow` per chunk within 1e-12 m³. A chunk with a nonzero spill or return is checked on
  the total only, and its rows are "unread (spill or return)".
- **Z2, the host's booking:** per fine chunk, `source_booked` − `source_in` equals `deviation_in` within 1e-12 m³ (ParFlow booked the
  requested sources and drain).
- **Z3, the host:** the exchange source equals the network's exchange per chunk within 1e-12 m³; each row's recorded residual equals
  its identity within 1e-12 m³; the cumulative Σ `dPond` equals the checkpoint's whole-domain pond × area minus its start value within
  1e-10 m³ at every boundary; Rain(p) of the two arms of each comparison agrees within 1e-12 m³ at every boundary.
- **Z4, the drain law (reported, not a gate):** per fine chunk, the booked capture against the sump ponds at the chunk's start, and
  the shortfall Sh against the host's removal. A nonzero Sh or a binding capacity cap is a finding, and it enters the arrival source
  as a_Sh.
- On R_h, Z1–Z3 run on the aggregated rows and on the piece rows.

Z is per arm. A comparison is read only when both of its arms pass Z0–Z3. Otherwise it is "incomplete (Z: arm, gate)". Every
tolerance is at least 20 times C_id's measured error (F3).

## 4. The labels (registered)

**4.1 The supply label of a total** (at a boundary, or a window's increments), with b_f (F7):
1. |D| < b_f and |ΔV| < b_f: **"below the floor"**.
2. |D| < b_f ≤ |ΔV|: **"loss-led"** (the supply agrees; the losses carry the change).
3. Otherwise: **"timing-led"** if 3|u| ≥ 2(|u| + |c|) and u · D > 0; **"arrival-led"** if 3|c| ≥ 2(|u| + |c|) and c · D > 0; else
   **"mixed"**.

**4.2 The row label** (per row, b_r): the same steps with the three supply terms u_r, c_r, l_r and D_r = u_r + c_r + l_r: "below the
floor", "loss-led", "timing-led", "arrival-led", **"routing-led"** (3|l_r| ≥ 2(|u_r| + |c_r| + |l_r|) and l_r · D_r > 0), or "mixed".
A depth row takes its V_F row's label only if the build shows that the depth of a row is a strictly increasing function of the row's
volume at the OBS endpoints (E's values, one curve per row over the six arms). Otherwise the depth rows are reported without a label.

**4.3 The arrival source** (totals, only where |c| ≥ b_f): **"residual-limited"** if 3|a_Res| ≥ |c| (this takes precedence); else
**"host-soil-led"**, **"surface-led"**, **"runoff-led"** or **"shortfall-led"** when 3|a_x| ≥ 2(|a_S| + |a_O| + |a_R| + |a_Sh|) and
a_x · c > 0; else **"mixed"**.

**4.4 The loss split** (reported, no label): ΔEx and ΔOut as shares of |ΔEx| + |ΔOut|, and the retained share ΔV / D.

**4.5 The OBS mapping** (reported): for each OBS exceedance of S_HC and S_QH at b that is a V_F total or row, or a depth row or mean,
the label of that total or row at that boundary; the counts by label. `W4b2u_review.json` keeps only the exceedance summaries, so L
recomputes the complete lists through W4b-2u's own comparison path, and their counts by part and observable must equal the summaries
(else the mapping is "unread (lists)"). The other OBS items
(P, the classes (i)–(iv), T_c, X_c) are listed with their counts and are not localized here.

## 5. The decision (precedence: the first matching row)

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

## 6. Predictions (registered; separate from the readings)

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

## 7. The tests (written before the code)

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

## 8. Costs and conduct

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

## 10. What this package carries (W4b-2u record §11.6; Codex's W4b-2u review §14)

- W4b-2u's original gate I failure and both post-failure amendments (§8-5, §8-7); B4's failed manifest and B5 (§8-9).
- The corrected eligibility and binding rules (W4b-2u review §2).
- I_Q's dense limit at the dry-out (515 dense exceedances at b/3 in chunks 74–75): the inner steps at Q are not settled there.
- T_Q's scope: the tolerance screen holds at Q only; it does not verify ×0.0001 at Q_K or under another coupling method.
- The host residual grows with refinement (C −9.6, H −28.9, Q −46.6, Q_K −59.4, Q_T −1.7 mL). The labels read a_Res for this reason.
- The restart-only arm exists at the half only.
- The inherited acceptance qualifiers (W4b-2v, W4b-2z): "screened", not "qualified".
- "Too coarse" is tied to the named observables, budgets and configurations.

## 11. Deviations

(None yet.)
