# W4b-2p pre-registration — the pathway of the coupling-led change, inside the chunks, from the W4b-2u archive

**Date:** 2026-11-13, registered before any build or run.

**Parent:** the W4b-2l record (`validation/sanity/W4b-2l_localization__2026-11-13.md`) §13: Codex's landed review integrated, with
the defects in §13.3 and the next step in §13.5. Codex's landed W4b-2l review (`validation/sanity/W4b-2l_critical_review__2026-11-13.md`,
untracked) §1–§4 and §12. The W4b-2l prereg §12, whose rules this package inherits.

**Registered on Arik's** "proceed with option 2" (2026-11-13): one archive-only localization package, with W4b-2l's corrections built
into its own build. The order: this registration, then a Codex review of it, then the amendments, the build (tests first), the stages
B, G, Z, L and S, the record, Codex's landed review, and Arik's call. This package chooses no schedule and no method.

**Status:** FINAL when committed. Deviations go in §12 before the affected gate or reading is evaluated. **LANDED 2026-11-14** (record `validation/sanity/W4b-2p_pathway__2026-11-14.md`; attempt 3 after §12-3 and §12-4, each Arik's call): **"supported"** -- the accounting support for a timing hypothesis: E1-E8 pass; the wall carries the timing difference in the first wetting (capped), the storage and the wall in the filling, the outlet in the outlet phase (its chunk clause 9 of 13, at the threshold); L_QH the same at about half; L_RC <= 0.0035 L; all OBS and dense items mapped; P1-P11 and P13 hit, P12 misses. **Codex's landed review integrated 2026-11-14** (record §13; two runs, both kept): not a completed registered package -- the numbers and E2-E8 reproduce independently, but E1 accepted outputs that L never wrote, so the registered decision row is **"incomplete" (E1)** and P11 misses; gates that do not fail closed, binding, scoring, test and units defects are the scope of an archive-only correction package (record §13.3). **Amended 2026-11-13, before the build,** on Codex's prereg review (§13): Z7 checks the interior sample times; the routing inside a chunk from the network's flow laws; the halves on one timestamp (the six odd halves unread); the class identities chunk by chunk, each directional item on its own; the decision renamed "the accounting support for a timing hypothesis", with phases, full denominators and a carry share of 1/3; the dense mapping over the whole dense population; the binding of external inputs, generated records and cross-record digests; the applicability gate Z11; the predictions relabelled.

**Label.** W4b-2p ("the pathway").

**Units.** As W4b-2l. Times are in d and volumes in L (the archive stores m³; 1 L = 1e-3 m³). The floors are b_f = 2/9 L for a total
and b_r = 0.1/9 L for a row. Each OBS item keeps its own W4b-2u budget b, in the item's own unit. Every numeric field of every JSON
that this package writes carries its unit.

## The questions

W4b-2l read the parent boundaries only. On L_HC = H − C, the supply difference to the network is delivery timing at 49 of 49 read
constant-rain boundaries: the water that waits in the sump pond and the water in transit. The network storage follows it at 31 of the
49. At the first wetting (boundaries 14–31) the storage difference is below the floor, and the exchange term is about −u. W4b-2l's
registered reading is "mixed", with "no method-directed step". Codex's landed review (§12) recommends an archive-only correction package
and a within-chunk diagnostic. This package does both, and asks:

1. **The interface classes.** 356 of S_HC's 618 OBS exceedances are P (156) and class (iii) (200). W4b-2l did not map them. What do
   these items measure on the represented arms, and which book carries their difference?
2. **The path inside the chunks.** **[Amended 2026-11-13 by §13-6]** 69,658 of S_HC's 70,276 exceedances are dense: they are at network samples inside the chunks. Through
   which book does the difference pass inside a chunk: the supply, the wall exchange, the routing or the outlet? What does the sump pond
   do inside a chunk, on each arm?
3. **Do the observables carry the timing?** The extra water of a timing-led supply goes into the storage, the wall exchange or the
   outlet. Does each of these observables hold part of it ("fed"), or does its difference run against the supply ("opposed")?
4. **The eligibility of a timing intervention.** Under the decision table of §6, can a timing-intervention test be registered next?

## The comparisons (as W4b-2l)

| name | X − Y | role |
|---|---|---|
| **L_HC** | H − C_id | the main comparison (W4b-2u's S_HC) |
| **L_HR** | H − R_h | the exchange cadence alone; at the halves, the only comparison inside a chunk with both host states |
| **L_RC** | R_h − C_id | the restart control (it must be small) |
| **L_QH** | Q − H | half → quarter (W4b-2u's S_QH) |
| **L_QC** | Q − C_id | reported |
| **L_KQ**, **L_TQ** | Q_K − Q, Q_T − Q | reported, never labelled |

**Not in this package:** any native run, replay or meter; a change to the coupler, the host, the ladder or any run-path code; a schedule
or a coupling method; the adoption of a timing method (the decision of §6 can only make a timing-intervention test eligible for
registration); a reading of the host state between host step ends.

**Archive:** `~/parflow-runs/w4b2p/` (fresh). Read only: `~/parflow-runs/w4b2u/` (the six arm directories, the W4b-2u records, the
meters), the inputs of W4b-2u's comparison reader that B discovers (§1), and the W4b-2l records of F12.

## 0. Facts read at registration (NOT predictions)

I read these on single arms, with scratch scripts in the session scratchpad (not archived). I computed no difference between arms, no
fate, no label and no decision term. B's dry run reproduces each fact through the build's own code (§1).

- **F1. The archive** (W4b-2l F1 as amended, and these fields): **[Amended 2026-11-13 by §13-14]**
  - each retained record (`iterates.json`, `retained`) holds per chunk and row `inflow` (m³/d), `E_proposal` (the exchange rate that
    the booked network solve was given), `E`, `accepted` (the solve's exchange total / dt, the archived `exchange_rate`) and `gap_m3`;
  - M43 holds N + 1 network samples per fine chunk (N = 40/m; Q_K 80/m), with `m43_off` the first index of each chunk. C_id, H, R_h, Q
    and Q_T hold 3,201 different sample times, Q_K 6,401;
  - matched by time: H − C_id 2,967 of 3,201 within 1e-9 d and all 3,201 within 0.6 µd; Q − H 3,049 and 3,201; R_h − C_id 3,201 within
    1e-9 d; Q − C_id 3,148 within 0.6 µd. W4b-2u's dense reader matches them by a canonical identity (parent p, local sample n).
- **F2. The network solve inside a chunk** (`solver.py` `run` and `step`; `coupler.py` `_fb_iterate` and `_correct`):
  - the inflow is constant in the chunk: I = `removed_prev` / dt;
  - each substep takes the exchange min(E_proposal, max(V_n / δt + I, 0)): a wall sink cannot remove more than the segment holds plus
    what it receives. I call this "the cap";
  - `accepted` is what the solve gave up. `_correct` re-advances the sub-models but does not repeat the network solve.
- **F3. The rebuild closes** (M46, §2.2, read with a scratch script on all six arms):
  - the exchange per chunk and row against `accepted` · dt: largest error 1.5e-18 m³;
  - the links against `link_vol`: 7.1e-14 m³; the outlet against `outlet_vol`: 6.0e-14 m³;
  - the cap binds on at least one substep in 327 of 1,520 row-chunks on C_id and R_h, 634 of 3,040 on H, and 1,264 of 6,080 on Q, Q_K
    and Q_T.
- **F4. The first wetting is supply-limited** **[Amended 2026-11-13 by §13-8]** (C_id only, every chunk read). C_id delivers nothing before chunk 14. In each of chunks
  14–30 all 19 rows are supplied and the cap binds on all 19 (323 row-chunks). In chunks 31 and 32 it binds on one row each, in chunks
  33–78 on none, and in chunk 79 on two rows. Chunk 30, row 5: I = 0.0245964 m³/d, E_proposal = 0.0248525 m³/d, accepted = 0.0245964
  m³/d, V = 0 at the chunk start. So in the first wetting the wall could take more than arrives, and the exchange equals the available
  water.
- **F5. The host inside a chunk** (the selected meters of W4b-2u §8-7: C_id M, H M, R_h M2, Q M2, Q_K M, Q_T M2; R_h's 160 pieces in
  `M2_Rh_pieces_meter.npz`). Per host step and row:
  - the top cell of R's row r is segment r's sump cell (r, 6) (`REP_COL` = `SUMP_COL`);
  - Σ `dPond_R` over a chunk equals the change of the sump pond W_r: largest error 2.2e-19 m³ on all six arms;
  - Σ `src_R` over a chunk equals minus the capture of row r: 6.5e-19 m³. The drain is the only source in R. It is a sink in the sump
    cell's soil at a constant rate (C_id chunk 44, row 18: −6.47e-6, −8.41e-6 and −9.11e-6 m³ on steps of 7.67e-5, 9.97e-5 and
    1.08e-4 d);
  - the sump pond's balance per step: `dPond_R` = `rain` + (`sx_in` − `sx_out`) + (`sy_in` − `sy_out`) − `sbnd_out` − `infil`, within
    1.2e-20 m³ on C_id, H and Q. The pond gains the rain and the run-on, and loses the infiltration into the sump cell;
  - C_id's and H's host step ends coincide at the end of every parent chunk. In ten parent chunks (0, 10, 20, 30, 40, 50, 60, 62, 71
    and 75) 15–19 earlier steps coincide as well. On C_id no half of a parent chunk is a host step end (0 of 80).
- **F6. P on the represented arms** (`w4b2a.rep_rows`): P_r = V_r + Pend_r + W_r + Δtop_r + Δsealed_r. Here top is the sump cell's soil
  storage and sealed is the sealed cells' storage, each from t = 0, with the specific storage. On C_id, P total minus (V + Pend + W) is
  20.31, 20.33, 20.35 and 20.38 L at boundaries 24, 36, 48 and 60. So P includes the waiting water and the water in transit, and its
  difference has no delivery-timing term (§2.6).
- **F7. Class (iii) on the represented arms** **[Amended 2026-11-13 by §13-4]** (`w4b2q.common_rep`, `contact_alloc`):
  - iii_out_r = (1 − sh_r) × the contact's gross outflow (`wet_in`) + the liners' outflow (R's (iii) host faces, the meter's
    `cls_iii_out`); iii_in_r = (1 − sh_r) × (`wet_out` + G) + the liners' inflow. On C_id, E's iii_out rows equal this exactly at
    0.1667 d and 0.2916 d;
  - the liners carry at most 9.8e-20 m³. The contact's net (`wet_in` − `wet_out` − G) equals the network exchange per chunk and row within
    2.2e-17 m³;
  - so iii_out is the network's exchange into the wall, less the layer-47 share sh. On C_id the totals agree with Ex to the fourth decimal (L) at
    boundaries 24, 36, 48 and 60, and the rows within 2.5e-17 m³ at 0.1667 d and 3.7e-5 m³ at 0.2916 d. sh is nonzero on 107 of
    C_id's 1,520 chunk-rows (largest 0.0436).
- **F8.** W4b-2u's `W4b2u_E.json` holds each arm's own value of every OBS item at the 8 endpoints (`runs[arm].items[].values`).
- **F9. What W4b-2l already shows** (record §3–§9 and §13): the parent-boundary terms and labels of L_HC, L_QH, L_HR, L_RC and L_QC. For
  example: on L_HC the supply is timing-led at 49 of 49 read boundaries, and the storage is consistent at 31 (at the other 31 of S it is
  below the floor). The parent-boundary clauses of §6 read the same terms, so their outcome is informed (§7).
- **F10. What I did not read** **[Amended 2026-11-13 by §13-11]** before this registration: any difference between arms inside a chunk (at a dense sample, a half or a host
  step); any fate of Ex or Out, apart from the signs in W4b-2l's tables; any difference of P or of a class item; the exchange regime of
  any arm except C_id; L_HR's decomposition at the halves.
- **F11. Inherited facts:** W4b-2l F2–F8 as amended (the drain law, the forcing, the supplement, the endpoints, the floors; no spill, no
  return and no full network on any arm).
- **F12. Frozen hashes** **[Amended 2026-11-13 by §13-7]** (sha256), checked by G and by every later stage:

  | file | sha256 |
  |---|---|
  | `w4b2u/W4b2u_review.json` | `19ebf8ae3be4ca4bc1d327c4923ea68d3547f7876c08b8af4320f8a24c7c41cf` |
  | `w4b2u/W4b2u_E.json` | `2e6edcef8148287229c705a2a89f4295f5cd0a618afc4d05e6bbf140644abb18` |
  | `w4b2u/W4b2u_B5.json` | `99850e22861cdecc8b3da6cc9d100809a6f0a0c6f133d5b6034ea685477849e9` |
  | `w4b2l/W4b2l_L.json` | `e3882285d3a7a661dd4c7589086baf80d2156bbbe747fd8b1e953ba4d4aba8c1` |
  | `w4b2l/W4b2l_summary.json` | `f45429fca35de691814228f7e0c766844e72919b04c34a68f6052caed4977f74` |
  | `w4b2l/W4b2l_Z2.json` | `b6760ce899d96ac0f73e365b171ff2a4091d934a8d703e85fe797633a40bdb2a` |

## 1. Stages and order **[Amended 2026-11-13 by §13-7, §13-14]**

1. **B** (`W4b2p_B.json`):
   - **The cold discovery.** A fresh interpreter installs the read hook before it imports any project module. It then runs the dry read
     of every reader path of G, Z, L and S: the configuration, W4b-2u's comparison reader (`_part_u` and `_compare`, all seven pairs),
     each arm's coupled file, checkpoints, retained records and M43, the selected meters and the pieces meter, R_h's piece-0 outputs, E,
     the supplement and the W4b-2l records. It writes every file opened under the archive root (`~/parflow-runs/`) with its sha256 and
     size. Files outside the root are listed apart; they are not inputs.
   - **The source closure.** B hashes the closure (the new driver, its imports, the new and inherited test files, this prereg) before the
     tests and again after them. The two hashes must be equal, and the closure must be clean in git.
   - **The tests:** `network/tests/test_w4b2p.py`, `test_w4b2l.py` and `test_w4b2u.py`. If a shared reader or a run-path file changes, B
     also runs the network and cases suites.
   - B passes only if the tests pass, the closure is unchanged and clean, and the discovery completes without an error.
2. **G** (`W4b2p_G.json`, the binding). For each file of B's inventory, G compares its current sha256 with its historical hash: F12, W4b-2u
   B5's manifest, the supplement's inventory, or the W4b-2u directory digests. A file with no historical hash is named, hashed into G and
   reported as "bound at G only". A missing file fails G. A missing hash fails G (None never equals None). A symbolic link fails G. The
   supplement must hold a complete decision, every eligibility record True and no open audit (W4b-2l §12-9).
3. **Z** (`W4b2p_Z.json`): the gates of §3, per arm and per pair.
4. **L** (`W4b2p_L.json`): the books and the readings of §2, §4 and §5.
5. **S** (`W4b2p_summary.json`): the decision of §6, the predictions of §7, and the reconciliation with the required-output inventory
   (§8.3).
6. Then Codex's landed review, and Arik's call.

**Every stage after B:**
- installs the read hook when its process starts, before it loads the configuration;
- refuses to read a file under the archive root that is not in B's inventory;
- verifies the frozen hashes of F12, B's manifest and the git HEAD again;
- binds the sha256 of each predecessor record that it reads (G binds B; Z binds B and G; L binds B, G and Z; S binds B, G, Z and L);
- records its command, its start and end times (ISO 8601), the power source, the caffeinate assertion, and a structured outcome: success,
  refusal, failure or exception. On any outcome except success it writes an attempt record (`<record>_attempt_<time>.json`).

No stage rewrites a written JSON. A stage refuses an existing output. I do not edit a file of the source closure while B runs, and I make
no commit between B and S. A failed stage is followed by a deviation (§12) and Arik's call before any continuation.

## 2. The books

### 2.1 At the boundaries (inherited)

W4b-2l §2 as amended by its §12-3, §12-4 and §12-6: Pend, Cap, Del, W, Ex, L and Out per row and in total; the host books; the terms u,
c, e = −ΔEx, o = −ΔOut, l_r and D; the arrival sources. The code is new (§8.1), but the rules are unchanged.

### 2.2 M46: the network inside a chunk (new) **[Amended 2026-11-13 by §13-1, §13-2]**

For arm A and fine chunk k, with the M43 samples (t_n, V_n), n = 0, …, N, and the retained record's `inflow` I and `E_proposal` E_p:
- δt_n = t_{n+1} − t_n;
- the delivery δDel_n = I · δt_n;
- the exchange δEx_n = min(E_p, max(V_n / δt_n + I, 0)) · δt_n. The cap binds on (n, r) when E_p,r > max(V_n,r / δt_n + I_r, 0);
- the net routing into row r, δR_n,r = V_{n+1},r − V_n,r − δDel_n,r + δEx_n,r. The links follow down the chain: δlink_r→r+1 =
  −Σ_{s ≤ r} δR_n,s. The outlet is δOut_n = −Σ_r δR_n,r;
- the cumulative books at sample (k, n) are the boundary books at k plus the sums over the substeps before n.

The routing per substep is defined by the network's identity. It includes the solver's Newton residual and its clip of V at zero. Its
sums are checked against the chunk's archived links and outlet (Z7).

### 2.3 The supply inside a chunk (new) **[Amended 2026-11-13 by §13-8]**

The delivery and the drain are uniform in a chunk (F2, F5). At a time t in fine chunk k, with f = (t − t_k) / dt_k:
- Del(t) = Del(k) + f · Pend(k); Cap(t) = Cap(k) + f · Pend(k + 1); Pend(t) = (1 − f) · Pend(k) + f · Pend(k + 1);
- so D = ΔDel is exact at every sample, and so is **the capture split** D = ΔCap + (−ΔPend);
- the sump pond W is known only at each arm's own host step ends (F5). So the supply split u / c is read only where both arms have a host
  state: at the common boundaries, and at L_HR's halves (§2.5).

### 2.4 The host inside a chunk (new; per arm) **[Amended 2026-11-13 by §13-10]**

At each host step end τ of arm A, per row: the sump pond W_r(τ) = W_r(k) + Σ `dPond_R`; its rain, run-on and infiltration (F5); the drain
(−`src_R`); the sump cell's soil storage (`dS_R`, `dSs_R`). The domain books per step: `dom_dS`, `dom_dSs`, `dom_dPond`, `dom_osum`,
`dom_src`, `dom_rain`. These are per-arm paths, each on its own times. Between two arms they are compared only at common host step ends.

### 2.5 L_HR at the halves, with the network balance (new) **[Amended 2026-11-13 by §13-3]**

W4b-2l §12-6 read the halves as states only, because the archive has no link or outlet sums per piece. M46 gives them. At parent p:
- **H** at its fine boundary 2p + 1: the boundary books (§2.1);
- **R_h** at the canonical sample (p, N/2) at time t_s: V, Ex, L and Out from M46; Del, Cap and Pend from §2.3 at t_s;
- **R_h's sump pond** at the end of piece 0 (t_p + d0, d0 = floor(ΔK_p / 2) µd), from two sources: piece 0's output pressure (max(p_top,
  0) × A at the sump cells) and the pieces meter (W(p) + Σ piece-0 `dPond_R`). They must agree within 1e-12 m³;
- **the time offset** t_s − (t_p + d0) is at most 0.6 µd. The bound of its effect on W is the largest |`dPond_R` / dt| of piece 0's last
  step × the offset. It must be at most b_r / 10 on each row and b_f / 10 in total. Otherwise the half is "unread (offset)";
- **the host books at the half** (S, P, R, Res, X, Rain, Sh) come from piece 0's rows, as W4b-2l §12-6.

Then u, c, e, o and l_r, the labels of §4 and the arrival source are read at the half as at a boundary.

### 2.6 The class identities (new) **[Amended 2026-11-13 by §13-4]**

Each OBS family is rebuilt from the books on each arm and compared with E's own value of the item (F8), at every endpoint, row and total:
- **P:** P_r = V_r + Pend_r + W_r + τ_r, where τ_r is the soil storage change of the sump cell and the sealed cells of row r from
  t = 0, with the specific storage (W4b-2a's storage function on the checkpoint states). So **ΔP_r = c_r + l_r + e_r + o_r + Δτ_r**
  (o on row 18 only; in total l cancels). P has no u term.
- **Class (iii):** iii_out_r = (1 − sh_r) · Σ `wet_in` + Σ the liners' outflow; iii_in_r = (1 − sh_r) · Σ (`wet_out` + G) + Σ the
  liners' inflow; iii_net = iii_in − iii_out. The remainder κ_r = iii_out_r − iii_in_r − Ex_r (the layer-47 share and the liners) is
  reported. So **Δiii_out_r − Δiii_in_r = −e_r + Δκ_r**.
- **Class (ii):** ii_out_r = sh_r · Σ `wet_in` + the top cells' x-face outflow (`cls_ii_out`); ii_in likewise.
- **Class (iv):** iv_out = the meter's `cls_iv_out` (row 18's 18 | 19 host faces) + Out (+ the overflow, zero under Z5); iv_in = the
  meter's `cls_iv_in`.
- **X_c** = ii_out + iii_out + iv_out, per row and in total. T_c is reported.

## 3. The gates

Tolerances are per chunk 1e-12 m³ and cumulative 1e-10 m³, unless stated. Each gate fails closed: a missing, unreadable or nonfinite
input is a failure, not a pass.

- **Z0–Z6, Z3′, Z3c, Z4 and Z5:** as W4b-2l §3 with its §12-3 to §12-5, rules and tolerances unchanged. Z4 (scale index 0, no binding
  cap, the capture equal to the sump pond at the chunk start × A, |Sh| ≤ 1e-12 m³) stays an interpretation gate.
- **Z7, M46** **[Amended 2026-11-13 by §13-1, §13-2]** (per arm and fine chunk):
  - the samples: exactly N + 1, finite and strictly increasing in time; the first at the chunk start and the last at its end within
    1e-12 d; the first and last V equal `V_seg` at the two boundaries within 1e-15 m³;
  - I equals `removed_prev` / dt from the chunk-start checkpoint within 1e-12 m³ over the chunk; `E_proposal` is present and finite;
  - per row: Σ δEx equals `accepted` · dt and (`seg_wet` + `seg_dry`) · dt; Σ δlink equals `link_vol`; Σ δOut equals `outlet_vol`.
- **Z8, the meters** (per arm):
  - the meter has each fine chunk once (R_h: its 80 aggregated chunks and its 160 pieces); its host step times are strictly increasing,
    and the last equals dt within 1e-12 d; every value is finite;
  - per chunk and row: Σ `dPond_R` equals the change of W_r; Σ `src_R` equals minus the capture;
  - per step and row: the sump pond's balance of F5;
  - per chunk: Σ `dom_dS`, `dom_dSs` and `dom_dPond` equal the rows' `dS`, `dS_ss` and `dPond`;
  - the selected meter's W4b-2u record passes (M-I1, M-I2, the logs equal, the norm gate: the meter clauses of W4b-2u's
    `coupled_valid_u`);
  - on R_h: for each additive field, the two pieces sum to the aggregated chunk.
- **Z9, the class identities** (per arm and family): each family of §2.6 equals E's value at every endpoint, row and total, within
  1e-12 m³. A family that fails is "unread (identity)" on that arm, and so is every item of that family in a comparison with the arm.
- **Z10, the halves** **[Amended 2026-11-13 by §13-3]** (per parent, for L_HR). Each of these conditions is operative: if it fails, that half is "unread (Z10: the
  condition)":
  - piece 0's removal equals α · Pend(p + 1) within 1e-12 m³, in total and per row;
  - the M43 sample (p, N/2) exists, is finite, and lies within 0.6 µd of t_p + d0;
  - the two sources of W at the half agree (§2.5), and the offset bounds hold;
  - the aggregated rows equal the sums of the pieces for every additive field, `dS_sump_soil` and `over_total` included;
  - Z4 holds on H and R_h.
- **R, the reproduction:** the parent-boundary terms of L_HC, L_HR, L_RC, L_QH and L_QC equal `W4b2l_L.json`'s within 1e-12 L, and their
  labels are equal. A difference is a finding, recorded with its location. It does not stop a reading: this package's own values are
  read.

A comparison is read at the boundaries only when both arms pass Z0–Z3 and Z5; inside the chunks it also needs Z7 on both arms. The
halves need Z8 and Z10. A class family needs Z9.

## 4. The readings

### 4.1 The inherited labels

W4b-2l §4.1–§4.3 as amended (§12-1, §12-8, §12-10): the supply label (timing-led, arrival-led, mixed, below the floor, supply flat), the
row supply label (with routing-led), the storage label (timing-, arrival-, exchange-, outlet- and, on rows, routing-carried),
storage-consistent, and the arrival source. They are read where their terms exist: at the boundaries, and at L_HR's halves.

### 4.2 The fate (new) **[Amended 2026-11-13 by §13-5, §13-9]**

For an observable Q at a reading point, with its supply D (in total D = ΔDel; on row r D_r = ΔDel_r + l_r):
- **"below the floor"** if |ΔQ| < the floor;
- else **"undefined (no supply difference)"** if D = 0;
- else **"fed"** if ΔQ · D > 0, and **"opposed"** if ΔQ · D < 0.

The observables are V, Ex and Out in total, and V_r and Ex_r per row. For Ex and Out, ΔQ is X's cumulative loss minus Y's: "fed" means
that the arm with more supply also lost more. On V, "fed" is W4b-2l's "storage-consistent".

### 4.3 The exchange regime (new) **[Amended 2026-11-13 by §13-9]**

On each arm, Ex = Ex^cap + Ex^law: the sums over the substeps where the cap binds on that arm and row, and over the others (§2.2). For a
comparison, ΔEx = ΔEx^cap + ΔEx^law exactly. The label of ΔEx:
- **"below the floor"** if |ΔEx| < the floor;
- **"supply-limited"** if 3|ΔEx^cap| ≥ 2(|ΔEx^cap| + |ΔEx^law|) and ΔEx^cap · ΔEx > 0;
- **"law-led"** by the same rule for ΔEx^law;
- else **"mixed"**.

The record adds the count of row-substeps where the two arms' regimes differ. A supply-limited exchange takes the water that arrives.
A law-led exchange follows the contact law, from the depth and the host's far pressure.

### 4.4 The fill-water label of P (new) **[Amended 2026-11-13 by §13-10]**

With ΔP_r = c_r + l_r + e_r + o_r + Δτ_r (§2.6), on the same dominance rule (3|x| ≥ 2Σ|terms| and x · ΔP > 0): **"arrival-",
"routing-", "exchange-", "outlet-"** or **"cell-storage-carried"**; else "mixed"; "below the floor" if |ΔP| < the floor.

### 4.5 The in-chunk storage label (new) **[Amended 2026-11-13 by §13-9]**

At a sample inside a chunk, ΔV = D + e + o (and + l_r on a row), with D undivided. On the same dominance rule: **"supply-carried",
"exchange-carried", "outlet-carried"** or, on a row, **"routing-carried"**; else "mixed"; "below the floor".

### 4.6 The OBS mapping, completed **[Amended 2026-11-13 by §13-4]**

W4b-2l §4.5 and §12-8, extended to every family. L recomputes the exceedance lists of S_HC and S_QH through W4b-2u's own comparison path.
The lists must equal the supplement's summaries and be unique, else the mapping is "unread (lists)". Each item gets its key, its family,
its identity's terms at its endpoint, and a label:
- V_F and depth: W4b-2l's labels and the fate;
- P: §4.4;
- iii (in, out, net): the fate of Ex_r and §4.3's regime label, with Δκ_r. If |Δκ_r| > |Δ(iii_out − iii_in)_r| / 3, the item is
  "exchange share not dominant" and keeps no label;
- ii (in, out, net): its share part and its host faces, reported;
- iv (in, out, net): the fate of Out, with its host-face part;
- X_c: the fates of Ex and Out, reported.

Each item's b stays in the item's own unit (m³ for volumes, mm for depth). The floor is in L. The two are never compared. Each unmapped item
is named with its reason.

### 4.7 The dense mapping (new) **[Amended 2026-11-13 by §13-6]**

For each dense exceedance of S_HC and S_QH (a V_F or depth row at a canonical sample): the M46 terms at that sample (row r: D_r, e_r,
l_r, and o on row 18), §4.5's label and the fate of V_r. The dense values of W4b-2u's comparison path must equal M46's V at the sample
within 1e-15 m³, else that list is "unread (dense values)". Depth rows take the V_F row's labels when W4b-2l §12-8's depth relation holds
on the dense values within 1e-9 mm.

### 4.8 The windows, completed **[Amended 2026-11-13 by §13-9]**

For each window and comparison (W4b-2l §12-2): the trajectory of every term through every common sample in the window (parent, fine,
half and dense), with the rows; the extrema with their samples; the entry and exit inventories; the increments; and the window
recomposition |ΔV − (D + e + o)| ≤ 2e-10 m³ at every sample, recorded. Where the supply split is read, the trajectory includes u, c and
the arrival terms.

### 4.9 The host path inside the chunks (reported, per arm) **[Amended 2026-11-13 by §13-10]**

In the first-wetting chunks (13–30), in the windows, and in the chunks that end at a named peak (43, 47 and 59): per host step and row,
W_r, the rain, the run-on, the infiltration, the drain and the sump cell's soil storage, each arm on its own times. Between arms, only at
the common host step ends.

### 4.10 The quantities that are not available (stated in the record) **[Amended 2026-11-13 by §13-2, §13-10]**

- W at common times inside a chunk on L_HC, L_QH, L_RC and L_QC: the host step ends of the arms differ (F5). So the supply split u / c
  inside a chunk is read only at L_HR's halves.
- The host state between host step ends.
- The network's link and outlet per substep apart from its identity (they include the solver's Newton residual and its clip).
- The outlet per row (only the total, from row 18).
- The host's exchange source is uniform in a chunk at the chunk's `accepted` rate. Where the cap binds, the network's exchange inside the
  chunk is not uniform. The two agree at the chunk end only.

## 5. The populations (registered exactly) **[Amended 2026-11-13 by §13-5, §13-9]**

- **S**, the constant-rain boundary set: the 62 boundaries 1–72 without 32–33, 62–65 and 68–71 (W4b-2l §12-2).
- **C_S**, the constant-rain chunks: the parent chunks p with p ∈ S ∪ {0} and p + 1 ∈ S. These are 0–30, 34–60 and 66: **59 chunks**.
- **The windows:** W_32 = chunk 32 (boundaries 32–33); W_A = chunks 62–64 (62–65); W_B = chunks 68–70 (68–71); W_C = chunks 73–75
  (73–76).
- **The edges:** chunks 31, 33, 61, 65, 67, 71 and 72. **The dry-out:** chunks 76–79. (59 + 10 + 7 + 4 = 80.)
- **FW, the first wetting:** boundaries 14–31 (18, all in S) and chunks 13–30 (18, all in C_S).
- **The interior samples** of parent chunk p: the canonical samples (p, n), n = 1, …, 39, matched on each arm by W4b-2u's canonical
  identity.
- **A chunk's fate** for an observable: the chunk is read if at least one of its interior samples is above the floor, and "fed" if at
  least 2/3 of its read samples are fed.
- **The halves:** the 80 parents; for the clauses, the halves of the C_S chunks (59).
- **The named peaks:** on L_HC, the total and row 18 at boundaries 44 and 48, and the outlet at boundary 60; on L_QH, the total and the
  outlet at 60, and row 8 at 74 (reported only: 74 is in W_C).
- **The phases** (reporting strata from W4b-2l's record §3): the first wetting (S ∩ 14–31), the filling (S ∩ 34–49) and the outlet phase
  (S ∩ 50–72: 50–61, 66, 67 and 72).
- A clause needs at least 10 read units (boundaries, halves or chunks). Otherwise it is "unread (too few)".

## 6. The decision table (S) **[Amended 2026-11-13 by §13-5]**

### 6.1 The clauses

| clause | what it asks | read on | rule |
|---|---|---|---|
| **E1** | readable and complete | all | B and G pass; Z0–Z3, Z5, Z7, Z8 and Z9 pass on all six arms and every pair; the required-output inventory (§8.3) is complete and valid by content |
| **E2** | the waiting water is the next capture | C_id, H | Z4 holds on both |
| **E3** | the supply is timing-led | L_HC, parents | timing-led at ≥ 2/3 of S_read; the total timing-led at 44 and at 48 |
| **E4** | the supply is timing-led inside the chunks | L_HR, halves | timing-led at ≥ 2/3 of the read halves of C_S (read: Z10 passes and not "below the floor") |
| **E5** | the storage carries it | L_HC | V fed at ≥ 2/3 of the read S boundaries and at ≥ 2/3 of the read C_S chunks; row 18 fed at 44 and at 48 (D_18 = u_18 + c_18 + l_18) |
| **E6** | the wall exchange carries it | L_HC | Ex fed at ≥ 2/3 of the read S boundaries and of the read C_S chunks; in FW, ΔEx supply-limited at ≥ 2/3 of the read FW boundaries and of the read FW chunks (a chunk is supply-limited when ≥ 2/3 of its read samples are) |
| **E7** | the outlet carries it | L_HC | Out fed at ≥ 2/3 of the read S boundaries and of the read C_S chunks; fed at 60 |
| **E8** | the same at the next refinement | L_QH | E3 (with its total at 60 instead of 44 and 48), E5 without the row clause, E6 without the FW clause, and E7 |
| **E9** | the restart control stays small | L_RC | V, Pend, W, Cap, Ex, Out and D in total below b_f at every parent boundary; V, D, Ex and Out in total below b_f at every interior sample of all 80 chunks |

Each share clause needs at least 10 read units (§5).

### 6.2 The decision (precedence: the first row that matches)

1. B fails: **"not run"**.
2. G fails: **"not current (binding)"**.
3. E1 fails: **"incomplete (the missing outputs or gates)"**.
4. A clause of E2–E9 is read and fails: **"not eligible (the failing clauses)"**.
5. A clause of E2–E9 is unread: **"not read (the unread clauses)"**.
6. Otherwise: **"eligible for a timing-intervention registration"**.

### 6.3 What S writes beside the decision

- **The pathway table:** per comparison, phase and observable (V, Ex, Out, P), the counts of fed, opposed, below the floor and
  undefined, at the boundaries, at the halves and in the chunks; the supply labels where they are read; the exchange regime labels.
- **The qualifiers:** each window's opposed fates with their samples; L_QH's row 8 at 74; the arrival source; Z4; the reproduction
  findings (R); the unavailable quantities (§4.10).
- **The carried fields** of §11.

### 6.4 The next step for each decision (Arik's call; this package chooses none) **[Amended 2026-11-13 by §13-5]**

- **"Eligible":** the registration of a timing-intervention test at C's cadence, against H and against C (for example, the capture
  delivered inside its own chunk). It must meet the W4b-2u record §11.6: the time ownership, the conservative booking, a capture known
  only after the host solve, the rollback, the convergence and the control comparisons. The windows' opposed fates and the first
  wetting's exchange regime are named as its test points.
- **"Not eligible":** the failing clause names the observable and the phase where the timing does not reach. The next step is a
  localization of that observable, or an end to the coupling-interval line with a finer interval chosen on cost (H or Q).
- **"Not read" or "incomplete":** the missing evidence is named.

### 6.5 What the decision does not establish

"Eligible" is an accounting consistency: the extra water of a timing-led supply is found in each observable, with the right sign. It is
not an intervention result, and it does not show that a timing method improves the named observables (Codex's W4b-2l review §12). The
shares are descriptive counts over correlated samples. The chunk clauses count chunks, not samples, to limit this.

## 7. Predictions (registered; separate from the readings) **[Amended 2026-11-13 by §13-11]**

Each prediction is scored by its clauses. A clause whose gate or population is not read is "unscored", not a miss. An observed gate
failure is a miss of the prediction about that gate, and the clauses that depend on it are unscored.

| | prediction | clauses | dependencies | novelty |
|---|---|---|---|---|
| **P1** | the gates pass | each of Z0–Z6, Z3′, Z3c, Z5, Z7, Z8 and Z9 per arm; Z4's scale, cap, capture-against-W and Sh per arm, separately; Z10 on all 80 halves | none | a reproduction for Z0–Z6 (W4b-2l) and for Z7–Z9 on the arms of F3, F5 and F7; new for Z9 on five arms and for Z10's added conditions |
| **P2** | R: the corrected build reproduces W4b-2l | the terms of each of the five comparisons; their labels | Z on the arms | a reproduction |
| **P3** | E3 holds | the 2/3 share; boundary 44; boundary 48 | Z on C_id and H | a reproduction (W4b-2l F9) |
| **P4** | E4 holds: L_HR's supply is timing-led at the halves | the 2/3 share | Z, Z7, Z8, Z10 | new (W4b-2l P7 found more water on its way on R_h at 49 of 62 halves, so u > 0 is informed; the label is new) |
| **P5** | E5 holds | the boundary share; the chunk share; row 18 at 44; at 48 | Z, Z7 on C_id and H | the boundary share is a reproduction (31 of 31 consistent); the chunk share is new |
| **P6** | E6 holds | the boundary share; the chunk share; FW boundaries supply-limited; FW chunks supply-limited | Z, Z7 on C_id and H | new (informed by F4 on C_id) |
| **P7** | E7 holds | the boundary share; the chunk share; boundary 60 | Z, Z7 on C_id and H | the sign at 60 is informed (W4b-2l's o); the shares are new |
| **P8** | E8 holds on L_QH | each of its sub-clauses | Z, Z7 on H and Q | the supply share is a reproduction (49 of 49); the rest is new |
| **P9** | E9 holds | the parent boundaries; the interior samples | Z, Z7 on C_id and R_h | the parents are a reproduction (below 0.0035 L); the samples are new |
| **P10** | the decision reads "eligible for a timing-intervention registration" | the decision row | all | follows from P1–P9 |
| **P11** | at least one window holds an opposed storage fate on L_HC | W_A, W_B or W_C, at any common sample | Z, Z7 | informed: W4b-2l's ΔV is negative with D positive at 64, 70 and 75 |
| **P12** | at ≥ 2/3 of S_HC's read P items, the fill-water label is exchange-, outlet- or routing-carried | the share | Z9 on C_id and H | new |
| **P13** | at ≥ 2/3 of S_HC's read dense exceedances, the fate of V_r is "fed" | the share | Z7 on C_id and H; the dense values | new |
| **P14** | M46 closes on every chunk of all six arms | Z7's exchange, links and outlet per arm | none | a reproduction (F3) |

## 8. The build

### 8.1 W4b-2l's defects (record §13.3; Codex's review §1–§4, §7, §8, §10, §11), fixed in this build **[Amended 2026-11-13 by §13-12]**

| W4b-2l defect | this build's rule | test |
|---|---|---|
| the configuration's reads escaped the hook (B called `config()` first; `real_config` caches `_twin_side`) | B's cold discovery in a fresh interpreter, the hook installed before any import (§1); every later stage installs its hook first | T17 |
| a hash missing at B and at G was accepted (None = None) | a missing hash fails G | T16 |
| Z did not verify the supplement again | every stage after B verifies F12 | T19 |
| L and S read Z2 and L without binding their hashes | each stage binds the sha256 of every predecessor record that it reads | T18 |
| S's reconciliation passed whenever B and G passed | S checks the required-output inventory of §8.3 by content | T20 |
| `half_boundaries` returned "read" with a bad allocation, a displaced or NaN M43 sample, or Z4 false; the aggregate check omitted `dS_sump_soil` and `over_total` | Z10's conditions are operative (§3) | T5 |
| L_QH's windows had parent boundaries only; no window recomposition | §4.8: every common sample, the rows, the extrema and the recomposition | T12 |
| P1's clauses omitted Z4's capture-against-W check | P1 scores each Z4 condition | T15 |
| P7 added an unregistered restriction | the populations of §5 are exact, with their counts asserted | T13 |
| an OBS item's b (its own unit) beside a floor in L, with no units | every numeric field carries its unit; b and the floor are never compared | T22 |
| the peak eligibility read L_HC's totals only | E3, E5 and E7 name each peak and each row clause | T14 |
| no explicit start and end times | each stage records both (§1) | T21 |
| B hashed the closure after its tests only | B hashes it before and after, and requires equality | T21 |
| the tests replaced the OBS reader with a fixture and the storage with `S_toy`; TI covered two arms; T18 asserted `b >= floor or b < floor` | the real OBS reader runs on the real archive in TI; the toy tests use the real storage function on real-schema states; a toy that replaces the OBS reader checks the fixture's schema against TI's real output; TI covers all six arms; no assertion can be always true | TI, T10 |

The pure functions of `w4b2l.py` that Codex's review reproduced (the terms, the labels and the dominance rule) are imported unchanged.
Its configuration, binding, half-boundary, completeness and stage code is not used.

### 8.2 The tests (written before the code) **[Amended 2026-11-13 by §13-12]**

The tests use toy archives with the real schema (W4b-2l's `toy_arm` and `make_src`, extended with retained records, M43 samples built
by the solver's rule, a per-step meter, a pieces meter and E-like items). They run the complete stage paths (B's discovery where it
applies, G, Z, L and S), except where a test names a unit.
- **T1, M46:** a toy chunk where the cap binds on some substeps: the exchange, links and outlet equal the toy's booked totals. A changed
  `E_proposal`, a moved sample time, a NaN or a missing sample fails Z7.
- **T2, the supply inside a chunk:** Del, Cap and Pend at a sample; the capture split; the check against M46's delivery.
- **T3, the meters (Z8):** a consistent toy meter passes. A moved `dPond_R` step (1e-10 m³), a changed `src_R`, a broken pond balance, a
  missing chunk or a piece that does not sum to its chunk fails.
- **T4, the class identities (Z9):** P with τ from the real storage function; class (iii) with a share and an inward part; a perturbed E
  value makes that family unread on that arm only.
- **T5, the halves (Z10):** each condition alone (an allocation off by 1e-6 m³; a sample displaced by 0.001 d; a NaN; Z4 false; the two
  W sources apart; the offset bound exceeded; `dS_sump_soil` or `over_total` not summed) makes the half unread. A valid half gives
  ΔV = u + c + e + o.
- **T6, the fate:** fed, opposed, below the floor (exactly at the floor is above it), undefined.
- **T7, the exchange regime:** one arm capped and the other not; ΔEx = ΔEx^cap + ΔEx^law; supply-limited, law-led and mixed; the
  regime-mismatch count.
- **T8, the fill-water label:** each carrier, mixed, below the floor; no u term enters.
- **T9, the in-chunk storage label.**
- **T10, the OBS mapping:** each family mapped; an unmapped item names its reason; the units; uniqueness; a count mismatch gives
  "unread (lists)".
- **T11, the dense mapping:** equal values; a mismatch gives "unread (dense values)"; depth rows take the V_F labels.
- **T12, the windows:** complete trajectories at every common sample, the extrema with their samples, a cancellation inside a window,
  the recomposition recorded.
- **T13, the populations:** S has 62 boundaries, C_S 59 chunks, FW 18 and 18, the halves of C_S 59; the lists are asserted.
- **T14, the decision:** each precedence row; each clause failing alone gives "not eligible (that clause)"; an unread clause gives "not
  read"; too few units; E1 incomplete.
- **T15, the predictions:** the clauses, unscored clauses, and a Z4 capture-against-W failure that makes P1 a miss.
- **T16, G:** a missing file; a hash missing at both B and G; a changed digest; a symbolic link; each frozen hash of F12 changed; a file
  bound at G only is named.
- **T17, the cold discovery:** a fixture module that reads an archive file at import, or inside a cached configuration, is found by B. A
  stage that opens an archive file outside the inventory refuses. A file outside the root is not an input.
- **T18, the predecessor records:** a Z record changed after L starts makes S refuse; a changed G makes L refuse.
- **T19, the supplement:** changed between Z and L, it makes L refuse.
- **T20, the inventory:** removing any one required output (for example L_QC, one arm's events, a window or the dense mapping) gives
  "incomplete" with its name; so do nonunique OBS keys, a failed Z6 on L_RC and a large recomposition error at a dense sample.
- **T21, conduct:** attempt records on a refusal, a failure and an exception; the start and end times; a closure file changed while B's
  tests run makes B fail.
- **T22, the units:** every numeric field of L's and S's JSON has a unit.
- **T23, R:** a toy `W4b2l_L.json` with one changed term: R reports it, and the readings continue.
- **TI (the real archive, read only, all six arms):** Z0–Z10 pass; the closures of F3, F5 and F7; W4b-2u's comparison reader reproduces
  the supplement's summaries; the dense values equal M46's V.

### 8.3 The required-output inventory (what S checks by content) **[Amended 2026-11-13 by §13-13]**

| output | required content |
|---|---|
| the Z gates | every gate of §3 for each of the six arms and the seven pairs, with its largest error and its tolerance |
| R | the five comparisons, 81 boundaries each, with the largest term difference and any label difference |
| the boundary readings | L_HC, L_HR, L_RC, L_QH, L_QC at the 81 parent boundaries (terms, labels, fates, regime); L_QH at H's 161 fine boundaries |
| the halves | L_HR at 80 halves: the terms, the labels and the Z10 state of each |
| the dense readings | the five labelled comparisons at the interior samples of all 80 chunks (3,120 each), with the fates, the regime and §4.5's label |
| the windows | 4 windows × 5 comparisons: the trajectories at every common sample, the extrema and the recomposition |
| the class identities | Z9 per arm and family |
| the OBS mapping | all 618 S_HC and 496 S_QH items, each mapped or named as unmapped with a reason; the keys unique |
| the dense mapping | all 69,658 S_HC and 57,175 S_QH dense exceedances, each mapped or named |
| the host paths | §4.9's chunks on each arm |
| the carried fields | §11, with the events of all six arms |
| the decision | each clause of §6.1 with its counts, units and state |

A count that differs from this table, a missing field, or a field without a unit makes the package "incomplete (the output)".

## 9. Costs and conduct

- Archive only: no ParFlow run. The estimates:
  - B: the cold discovery (one pass of every reader path, about 10 min) and the three test files (about 10 min);
  - G: hashing the six arm directories (173,759 files, about 7.1 GB) and the other inputs: several minutes;
  - Z and L: 1,286 checkpoints, six coupled files with their M43 samples, six selected meters and the pieces meter, 80 piece-0 outputs,
    and W4b-2u's comparison reader for the OBS and dense lists: minutes, a few GB of memory at most;
  - S: seconds.
- Read `pmset -g batt` before every stage. A launch on battery needs a logged deviation first and Arik's explicit authorization. Each
  stage runs under `caffeinate -s -i`, and its record holds the assertion read on behalf of its process.
- No edit of a source-closure file while B runs, and no commit between B and S (the later stages require B's git HEAD). A deviation that
  changes this prereg after B needs a new B attempt (B2, …), bound to the new HEAD.
- The record goes to `validation/sanity/W4b-2p_pathway__2026-11-1x.md`, with every reading tied to the JSON field that holds it.

## 10. What comes out, and the decisions it feeds

- The decision (§6.2) with the pathway table, the qualifiers and the next step (§6.3, §6.4).
- The per-boundary, per-half, per-sample and per-window books, fates and labels for each comparison.
- The interface classes: the identities of P, (ii), (iii), (iv) and X_c on each arm, and the complete OBS mapping.
- The dense mapping of the 69,658 S_HC and 57,175 S_QH dense exceedances.
- The host's path inside the chunks on each arm.
- The predictions scored, and R.

Arik decides the next package (§6.4).

## 11. What this package carries

- W4b-2l's registered reading ("mixed", "no method-directed step"), its attempt 2 after §11-2, and Codex's landed review (record §13).
  This package does not rewrite them. Its decision is a separate field under its own table.
- W4b-2u's carry list (W4b-2l §10 and §12-13): the events against W‴ for each arm (from the supplement, bound by its hash), with the
  brackets, the named depletions and the censoring states; I_Q's dry-out limit (parents 74–75); T_Q's scope (Q only); the residual
  growth (each arm's signed residual prefix and Σ|`resid_ss`| at every parent boundary); the restart arm at the half only; C′'s
  unchanged M41′ rule and ceilings; the inherited acceptance qualifiers by name (W4b-2v "screened, not qualified"; W4b-2z's post-failure
  reader correction); the saturation and sump-soil fields.
- The W4b-2l findings of Codex's review: the halved-chunk booking one step finer (record §13.2 item 6); P7's registered population (49 of
  62); the L_RC arrival-source terms that reach 0.019 L and largely cancel.

## 12. Deviations

**12-1. Clarifications of the implementation, found during the build (logged 2026-11-14, before B).** None changes a registered rule,
a population, a label, a threshold or a decision row.
1. **G's binding reads.** G's directory digests of the six arm directories and its check of the supplement's producer inventory hash
   every file in those directories (173,759 files). They are hashing reads for the binding, not inputs of a reading. They run with the
   read registry paused, so §1's rule "refuses to read a file under the archive root that is not in B's inventory" applies to every
   other read of G and to every read of Z, L and S. B's discovery still runs every reader path that opens an input.
2. **Bytecode caches.** The import system opens the `__pycache__/*.pyc` file of a closure source. Such a file is classed with its source
   (§13-7's classes), not as a repository file outside the closure.
3. **A missing hash.** B records a discovered archive file that has no hash. G fails on it, as §1 and §13-7 register ("a missing hash
   fails G"). B itself does not stop on it, so that G's rule is the one that acts.
4. **W4b-2l's readers.** §8.1 names the pure functions imported unchanged from `w4b2l.py` (the terms, the labels, the dominance rule). The
   build also imports `load_arm`, `z_arm`, `pair_check`, `book`, `read_comparison` (the parent boundaries), `depth_check`,
   `obs_lists_real` and `real_config` (called inside the read hook by every stage, so its cached reads are recorded). These are the
   readers and gates that Codex's landed review reproduced. W4b-2l's binding, half-boundary, completeness and stage code is not used. R
   checks `read_comparison` against W4b-2l's landed record.
5. **Z11's drain check.** The ladder sets `drain_q_hat_weight=0.0` in `w4b_ladder.coupler_for`, which `run_coupled` calls (the W4b-2u
   arms ran through `run_coupled`). Z11 checks both sources, and the absence of a `supply` keyword in that `Coupler` call.
6. **The read hook in a stage process.** A stage started from the command line records from the first line of the driver (before any
   project import), not only from the stage's start.
7. **The units of the count maps.** A count map (for example the labels of a population) is a dict from a label to its count. Each label
   is listed in the units table with the unit "count". A label outside the table makes L or S fail, so a new label cannot pass silently.
8. **Test fixtures corrected during the build** (no assertion relaxed): the toy's `m43_off` had lost its final entry; a perturbed toy
   archive now gets its own toy supplement before G (else G fails first, correctly, and the Z gate under test is never reached); T1c
   doubles the proposal only on the rows where the cap binds on every substep (the toy's chunk 20 has one row that it does not cap); T11b
   and TI-F move a volume item (a depth item's tolerance, 1e-9 mm, equals the 1e-9 change they applied).

## 13. Amendments before the build (Codex's prereg review, 2026-11-13)

Codex reviewed this registration at `542542c` (`validation/sanity/W4b-2p_prereg_critical_review__2026-11-13.md`, untracked, sha256
`bc84796f6a8431d7b1c63041811ef4c2a81c04c86ffddbc2e219cef2202be481`): **"Amend before building."** The central exchange rebuild reproduces
on all six arms (capped row-chunks 327, 634, 327, 1,264, 1,264 and 1,264; exchange within 1.84e-18 m³), and so do F4–F6, the frozen hashes
and the populations. Each amendment below is registered before any build. The original text stays, with dated markers. Where an amendment
and the original text differ, the amendment governs. The review's diagnostics are information that I read before these amendments (§13-11).

### 13-1 Z7 checks the interior sample times (review 1)

- Z7 adds: every interior sample time follows the booked substep schedule. t_n equals t_k plus the solver's accumulated steps of
  dt_k / N (the last step truncated) within 1e-12 d, as W4b-2u's strict M43 check (`w4b2u.py:849`). The retained record of chunk k has
  `k`, `t` and `dt` equal to the coupled chunk's within 1e-12 d. Matched samples of two arms lie within 1e-6 d (§13-14).
- A changed `E_proposal` that stays above the available water on every substep where the cap binds changes no book of M46: the exchange
  there is the available water. Such a change cannot be detected by a closure, and it does not need to be. On the rows where the cap
  never binds, Z7 adds |E_proposal − `accepted`| ≤ 1e-12 m³/d; on the other rows, E_proposal ≥ `accepted`. T1 is narrowed to these cases.

### 13-2 The routing inside a chunk from the network's flow laws (review 2)

- **The routing book** inside a chunk is the network's own flow laws, evaluated at the archived end state of each substep: the solver's
  step is backward Euler, so its links and outlet use the head at the step's end (`solver.py:149`, `:165`). δlink_n and δOut_n are those
  rates at V_{n+1} × δt_n, from the network that the W4b ladder builds for these arms (the builder used is named in the record and is in
  B's closure). This needs zero clip and no full segment: each retained record's clip volume (`wl.books.clip`) is zero, and Z5 holds.
- The routing of §2.2 by the identity is kept as a second book, and **the numerical residual** ε_n = δR_n − (the algebraic net routing)
  is reported per substep and row.
- Z7 adds: the algebraic links and outlet sum to `link_vol` and `outlet_vol` per chunk within 1e-12 m³ (review diagnostic: 3.0e-17
  m³); the largest |prefix of ε| ≤ 1e-12 m³ (review diagnostic: 7.1e-14 m³). If a chunk fails, its routing inside the chunk is "unread
  (flow laws)". §4.10's statement that the substep links and outlet are unavailable apart from the identity is withdrawn.

### 13-3 The halves: one timestamp (review 3)

- **All half books use one time, t_h = t_p + d0** (H's boundary 2p + 1 and the end of R_h's piece 0). R_h's network books at t_h come
  from M46 only when t_h is an M43 sample: that is, when ΔK_p is even in µd, so that the sample (p, N/2) is at t_h within 1e-12 d.
- ΔK_p is odd on parents 74–79. Those six halves are **"unread (odd half: no common time)"**. All 59 halves of C_S are even. §2.5's
  offset rule and its slope estimate are withdrawn (an estimate is not a bound).
- With f = d0 / ΔK_p = 1/2: Del, Cap and Pend at t_h by §2.3; W at t_h from both sources (agreement within 1e-12 m³: review diagnostic
  1.09e-19 m³); the host books from piece 0's rows.
- Z10 adds, each operative: H's boundary 2p + 1 at t_h within 1e-12 d; piece 0's identity and duration (d0 µd); the host-state prefixes at
  the half (the cumulative Σ(`dS` + `dS_ss`) of piece 0 against the storage change from the chunk-start checkpoint to piece 0's output
  state, within 1e-10 m³); the row and total recomposition at the half (Z6's storage and arrival-source identities, ≤ 2e-10 m³).
- **The exchange timing discrepancy** at the half, δX = Ex_network(t_h) − X_host(t_h) per arm, is reported. It is not a term of either
  identity: e uses the network's Ex, and the arrival source uses the host's books only. (Review diagnostic on R_h: −7.37e-7 m³ at parent
  31 and +6.14e-5 m³ at parent 79.)

### 13-4 The class identities, chunk by chunk, and each directional item on its own (review 4)

- F7 and §2.6 are corrected. The share varies by chunk, so the allocation is made before the sum:
  - iii_out_r = Σ_k (1 − sh_k,r) `wet_in`_k,r + Σ_k (the liners' outflow)_k,r;
  - iii_in_r = Σ_k (1 − sh_k,r) (`wet_out` + G)_k,r + Σ_k (the liners' inflow)_k,r;
  - ii_out_r = Σ_k sh_k,r `wet_in`_k,r + Σ_k (the top cells' x-face outflow)_k,r; ii_in_r = Σ_k sh_k,r (`wet_out` + G)_k,r + Σ_k (the top
    cells' x-face inflow)_k,r.
- F7's "the liners carry at most 9.8e-20 m³" is wrong for the inflow. On C_id the cumulative liners' outflow is about 1.7e-18 m³, but
  their inflow is 3.58e-5 m³ (0.036 L) (review diagnostic).
- **Each directional item is mapped on its own signed difference.** For iii_out, iii_in, iii_net, ii_out, ii_in, ii_net, iv_out, iv_in,
  iv_net and X_c: the item's difference is split into its own components (the contact part, the host-face part and, for iv and X_c, the
  outlet), each with its difference. The item's label is the dominant component (3|x| ≥ 2Σ|components| with sign agreement), else
  "mixed", and "below the floor" if |Δitem| < the floor. Its fate is read on its own difference against D (§13-5). The fate of Ex is not
  assigned to iii_in, iii_out or iii_net, and the fate of Out is not assigned to iv_in. §4.6's "exchange share not dominant" rule is
  withdrawn.
- X_c gets its full gross-out decomposition: the contact's gross outflow (Σ `wet_in`), the host faces' outflows ((ii), (iii) liners,
  (iv)) and Out.

### 13-5 The decision: explicit denominators, phases, a carry share, and an honest name (review 5)

§6.1 and §6.2 are replaced. The review showed that, among the above-floor parent boundaries, every observable's "fed" share is already
100 % from W4b-2l's terms (L_HC: V 31, Ex 49, Out 14 fed; 31, 13 and 48 below the floor of 62), and that a fed outlet clause could pass
with 48 of 62 boundaries showing no detectable outlet difference.

- **The name:** S writes **"the accounting support for a timing hypothesis"**: "supported", "not supported under this rule (the failing
  clauses)", "not read (the clauses)", "incomplete (the missing or corrupt evidence)", "not current (binding)" or "not run".
- **The carry test** at a unit (a boundary, a half or a sample), with D the supply (§13-9): if |D| < the floor, the unit is "undefined
  (supply below the floor)". Else the observable Q **carries** the supply when ΔQ · D > 0 and ΔQ / D ≥ 1/3. The signed share
  s_Q = ΔQ / D is reported at every unit. For Ex and Out, ΔQ is the loss difference.
- **A chunk carries** when at least 2/3 of its 39 parent-interior samples carry. The 39 samples are the full denominator: undefined and
  below-floor samples count against.
- **The phases and their registered carriers** (the phases come from W4b-2l's record §3; they and their carriers are informed by it). Each
  phase uses its full population. A chunk belongs to the phase of its end boundary:

  | phase | boundaries (count) | chunks (count) | carriers |
  |---|---|---|---|
  | the first wetting (FW) | 14–31 (18) | 13–30 (18) | the wall exchange Ex |
  | the filling | 34–49 (16) | 34–48 (15) | the storage V and the wall exchange Ex |
  | the outlet phase | 50–61, 66, 67, 72 (15) | 49–60, 66 (13) | the outlet Out |

  The other S boundaries (1–13) and C_S chunks (0–12) hold no delivery on C_id. They are reported, in no clause.
- **The clauses** (each on its full population):

  | clause | read on | rule |
  |---|---|---|
  | **E1** | all | B and G pass; Z0–Z8, Z10 on the 59 halves of C_S, and Z11 (§13-8) pass on every arm and pair, Z3c and Z6 included (operative, not only recorded); the required-output inventory (§8.3, §13-13) is complete by content |
  | **E2** | C_id, H | Z4 holds on both |
  | **E3** | L_HC, boundaries | in each phase, the supply is timing-led at ≥ 2/3 of the phase's boundaries; the total timing-led at 44 and at 48 |
  | **E4** | L_HR, halves | in each phase, the supply is timing-led at ≥ 2/3 of the halves of the phase's chunks |
  | **E5** | L_HC | in each phase, each carrier carries at ≥ 2/3 of the phase's boundaries and at ≥ 2/3 of its chunks; in FW, the difference of Ex is carried by capped substeps (§13-9) at ≥ 2/3 of the FW boundaries |
  | **E6** | L_HC, peaks | row 18 fed at 44 and at 48 (row supply D_18, §13-9), its share reported; Out carries at 60 |
  | **E7** | L_QH | E3 (with its total at 60 in place of 44 and 48), E5 and Out carries at 60 |
  | **E8** | L_RC | as the original E9 |

- **The precedence:** "not run"; "not current (binding)"; "incomplete" (missing or corrupt required evidence: E1); "not supported under this
  rule" (a clause evaluated and failing); "not read" (a clause whose population cannot be evaluated); else "supported". Every unread or
  failing clause is reported, whichever row matches.
- **What it means:** "supported" says that, in each phase, the books hold a third or more of a timing-led supply difference in the
  registered carrier, with its sign. It is an accounting consistency, not an intervention result. A timing-intervention registration can
  follow on Arik's call; this package does not establish its efficacy. "Not supported" names the phase and the carrier where the carry
  test fails; it does not show that the timing does not reach there (for example, an opposed storage can follow increased losses).
  §6.4's "eligible" wording and its next steps are replaced by these.

### 13-6 The dense mapping covers the whole dense population (review 6)

- The dense exceedances are not all inside the chunks. Through the real comparison reader (review diagnostic):

  | dense exceedances | S_HC | S_QH |
  |---|---|---|
  | V_F rows | 32,264 | 26,187 |
  | depth rows | 33,659 | 28,132 |
  | V_F totals | 1,845 | 1,389 |
  | depth means | 1,890 | 1,467 |
  | total | 69,658 | 57,175 |
  | of which at parent endpoints | 1,769 | 1,462 |

  The questions' "inside the chunks" is corrected to "at the dense samples, 1,769 of them at parent boundaries".
- §4.7 maps every item: rows, totals and means, with its canonical key, the endpoint keys kept. The 3,120 parent-interior sample locations
  per comparison are a different population from the dense exceedances.
- `_compare`'s dense values are differences. The check compares the volume difference with M46's ΔV in m³ within 1e-15 m³, and the depth
  difference with ΔV converted by the registered relation (W4b-2l §12-8) within 1e-9 mm.

### 13-7 The binding: external inputs, generated records and cross-record digests (review 7)

- **Files outside the archive root.** B lists every file opened outside the root, in classes: the repository's files (each must be in
  B's source closure, clean in git, or B fails); the Python environment (the interpreter and its packages, bound by B's environment
  record of versions); and named operating-system files (`/usr/share/zoneinfo/*`, `/System/*`, `/Library/*`, `/dev/*`), exempt by
  name. Any other file outside the root fails B.
- **Generated predecessor records.** The stage records of this package (`W4b2p_*.json`, their attempt records and junit files under
  `~/parflow-runs/w4b2p/`) are declared paths. A later stage admits them by this declaration, not by B's inventory, and binds each by
  its sha256 when it reads it. B does not list its own record.
- **Cross-record digests.** Each record holds the digests of the records it read. S checks that the digests of B, G and Z held in L, of B
  and G held in Z, and of B held in G equal the sha256 of the records that S itself reads. A mismatch makes S "incomplete (binding)".
- **The hook** is a `sys.addaudithook` handler for the `open` event, so `builtins.open`, `io.open`, `os.open`, `numpy.load` and the pfb
  reader are all seen. T17 tests each of these. A symbolic link anywhere in an input's path (a leaf or an ancestor) fails G.
- **F12 is extended** with the W4b-2l conduct and binding records that S carries, and with the review documents:

  | file | sha256 |
  |---|---|
  | `w4b2l/W4b2l_B2.json` | `e1aca5808daf0d7e377c4a2a1575dd0673784def3ac0b9e3914b1bb690187c18` |
  | `w4b2l/W4b2l_G2.json` | `266e488f18ffb08d847941cd2cb9145566f3bc26e7208992ed7d45c1212ca545` |
  | `w4b2l/W4b2l_B.json` | `e63dcdd27f581d74c3fd4617ec97d12483c001801425ff02fa6886966df066a9` |
  | `w4b2l/W4b2l_G.json` | `40f4f944868dc7b8daa03f0439069fd556c777845422d66282ad123129bec7df` |
  | `w4b2l/W4b2l_Z.json` | `7255ace0e9fbcae44918ac8bd222c62ddaa086ea30bb09faa87c59c33d7915af` |
  | `w4b2l/W4b2l_L_attempt1_refused.log` | `25e59c4dc893c62a6b3393958474b4fb59bbe13cd71ac8fac40033e67a1e0847` |
  | `validation/sanity/W4b-2l_critical_review__2026-11-13.md` (untracked) | `c2f6a9def41920ee686fb2e0b1e005d3f132680eca6a76de14180627dafbad39` |
  | `validation/sanity/W4b-2l_prereg_critical_review__2026-11-13.md` (untracked) | `8eb7dab5162186b2129a0a5f60e1f43b1a115d12e0eb2a90faf8c5228d5e9d08` |
  | `validation/sanity/W4b-2p_prereg_critical_review__2026-11-13.md` (untracked) | `bc84796f6a8431d7b1c63041811ef4c2a81c04c86ffddbc2e219cef2202be481` |

  The W4b-2l prereg and record are tracked files in B's closure. A file bound at G only stays "bound at G only"; it is never called
  historically verified.

### 13-8 The applicability of the supply inside a chunk (review 8)

- **Z11, applicability** (per arm): the ladder's `drain_q_hat_weight` = 0; the feedback's `on_limit` = "flag" and no `hold_rate` halving
  (so no `hold_carry`); no supply term; the retained `inflow` × dt equals the chunk-start checkpoint's `removed_prev` within 1e-15 m³
  (review diagnostic: 5.4e-20 m³); no feedback halving on any retained chunk; Z5. If Z11 fails on an arm, §2.3 and §13-3 are unread on
  that arm. Z5's exclusion of spill and return stays: neither is added to the network books.
- §2.3's formulas are an ownership convention (uniform booked rates), not a measurement of parcel transit or of the pond's depletion.
- "Supply-limited" means limited by the substep's starting storage plus its prescribed inflow. It excludes the routed inflow of the same
  step. (Review diagnostic: on C_id the cap binds on all 12,920 row-substeps of chunks 14–30.)

### 13-9 The label definitions, completed (review 9)

- **The names.** D = ΔDel in total. On a row, **D_r = Δdel_r + l_r** (W4b-2l's row supply, with Δdel_r = ΔDel_r the delivery alone). The
  fate and the carry test of a row use D_r. §4.5's and §4.7's row terms are Δdel_r, l_r, e_r and o (row 18): routing is never added
  twice.
- **The regime split** is renamed: "the difference carried by capped substeps" (ΔEx^cap) and "by uncapped substeps" (ΔEx^unc). The
  uncapped rate is the frozen chunk proposal, not a contact-law evaluation inside the chunk. The labels are "capped-carried",
  "uncapped-carried", "mixed" and "below the floor". The regime of a row on a canonical interval (p, j − 1 → j) is "capped" if the cap
  binds on any of its substeps there. The mismatch count is over rows and canonical intervals.
- **The parent-interior samples** n = 1, …, 39 include fine boundaries: n = 20 on H; n = 10, 20 and 30 on Q, Q_K and Q_T. Q_K's sample
  (p, 2n) matches Q's (p, n) (W4b-2u's alignment).
- **The chunk states** for an observable: "carries", "opposed" (≥ 2/3 of its 39 samples opposed: ΔQ · D < 0 with |ΔQ| and |D| at least
  the floor), "below the floor" (≥ 2/3), "undefined" (≥ 2/3), else "mixed".
- **The windows:** the row recomposition includes the routing; both the storage and, where the split is read, the arrival-source
  recompositions are recorded; the trajectories are given both as cumulative values and as increments since the window's entry.

### 13-10 P, the host path and the unavailable quantities (review 10)

- "P has no u term" means an explicit algebraic cancellation, not an absence of timing sensitivity: c, l, e, o and τ can all respond to
  the cadence.
- The comparison of the rebuilt P and class values with E is a regression and mapping check. It is not an independent physical validation:
  E was produced from the same definitions and books. (Review diagnostic: with the chunkwise allocation, P, the (ii)/(iii)/(iv)
  directional values and X_c reproduce E exactly on all six arms.)
- `dS_R` and `dSs_R` cover R's row (the top cell and the sealed cells), not the sump cell alone. §2.4 and §4.9 report them as R's storage.
- §4.10 is narrowed: what is not available is a common host state at a generic dense time. Available exceptions: L_QH has common host
  states at H's 161 fine boundaries; C_id and H share host step ends in ten parents (F5), where W and the host books are compared (not the
  network books, which are at the M43 samples); the outlet is on row 18 only; the substep routing comes from the flow laws (§13-2).
- §4.9's chunks are parent chunks; on each refined arm they cover the fine chunks p·m, …, p·m + m − 1.

### 13-11 F10, the information read before the amendments, and the predictions (review 11)

- **F10 is narrowed.** My scratch scripts computed and displayed single-arm quantities only: the closures, the cap counts on all six arms
  (single-arm regime information), C_id's chunk regimes, the meter closures, and C_id's P and class identities. I computed no difference
  between two arms. No scratch transcript is archived, so this cannot be verified independently.
- **Read before these amendments: the review's diagnostics**, among them: the parent-boundary fate counts of §13-5; L_HC's interior chunk
  fates (V fed at 28 of 28 readable chunks, Ex 46 of 46, Out 12 of 12; 31, 13 and 47 of 59 below the floor); the dense composition of
  §13-6; the half-74 discrepancy; the algebraic flux closures. The predictions below are labelled with this.
- **§7 is replaced:**

  | | prediction | clauses | dependencies | novelty |
  |---|---|---|---|---|
  | **P1** | the gates pass | each of Z0–Z8, Z11 per arm and Z3c, Z6 per pair; Z4's scale, cap, capture-against-W and Sh per arm; Z10 on the 74 even halves; the six odd halves unread | none | a reproduction (F3, F5, F7 and the review's diagnostics on all six arms) |
  | **P2** | R reproduces W4b-2l | the terms and the labels of each of the five comparisons | Z0–Z6 on the arms | a reproduction |
  | **P3** | E3 holds | the share in each phase; 44; 48 | Z0–Z6, Z11 on C_id and H | a reproduction (49 of 49 timing-led covers every phase boundary) |
  | **P4** | E4 holds | the share in each phase | Z7, Z8, Z10, Z11 on H and R_h | new (u > 0 at the halves is informed by W4b-2l's P7) |
  | **P5** | E5 holds in FW | Ex at the boundaries; Ex in the chunks; the capped-carried share | Z0–Z7, Z11 on C_id and H | the boundaries are informed (−e/u between 0.94 and 1.01); the chunk shares are new; the capped share is informed (F4) |
  | **P6** | E5 holds in the filling | V and Ex at the boundaries; V and Ex in the chunks | as P5 | informed at 44 and 48 (shares 0.63/0.37 and 0.57/0.43); the rest new; the signs informed by the review |
  | **P7** | E5 holds in the outlet phase | Out at the boundaries; Out in the chunks | as P5 | informed at 60 (share 0.54); the rest new |
  | **P8** | E6 holds | row 18 at 44; at 48; Out at 60 | as P5 | informed |
  | **P9** | E7 holds on L_QH | each sub-clause | Z0–Z7, Z11 on H and Q | the supply is a reproduction; the carry shares are new |
  | **P10** | E8 holds | the parents; the samples | Z0–Z7 on C_id and R_h | the parents are a reproduction; the samples new |
  | **P11** | the decision reads "supported" | the row | P1–P10 and E1's content | follows |
  | **P12** | at ≥ 2/3 of S_HC's P items above the floor, the fill-water label is exchange-, outlet- or routing-carried | the share | Z9 on C_id and H | new |
  | **P13** | at ≥ 2/3 of S_HC's dense exceedances, V's fate at the sample is "fed" (|D| ≥ the floor) | the share | Z7 on C_id and H; the dense values | the signs are informed by the review's chunk fates |

  The original P11 (an opposed storage in a window) is already established by W4b-2l's boundaries 64, 70 and 75. It is withdrawn as a
  prediction and kept as a reported qualifier. The original P14 is part of P1.

### 13-12 The tests: unit, schema-contract and real-reader integration tests named apart (review 12)

- **This amendment relaxes an inherited promise, and says so.** W4b-2l §12-12 promised complete stage paths with no mocked reader. W4b-2u's
  OBS reader cannot run on a toy archive (it reads ParFlow logs, decks, meter records and the comparison context). So the toy-archive
  stage-path tests (G, Z, L, S) replace that one reader with a fixture, and a schema-contract test checks the fixture's records against
  the real reader's output keys and types. The real reader runs in the integration tests TI, on all six arms.
- **Real-reader failure propagation (TI-F),** on the real archive with in-memory changes only: one exceedance removed from the real
  reader's output gives "unread (lists)"; one dense value changed gives "unread (dense values)"; one interior M43 sample moved by 8.68 µd
  gives a Z7 failure.
- **Added cases:** an interior timestamp moved with the chunk closure unchanged; a changed proposal that stays capped (no book changes, and
  none is flagged); varying shares and a nonzero inward liner flow; a gross item whose sign differs from the net; an odd half; dense
  totals, means and endpoint keys; each denominator rule, with undefined and below-floor samples in a chunk; a generated predecessor
  admitted by its declaration; a cross-record digest disagreement.
- TI asserts the registered tolerances only. If TI fails before B, it is a finding and a deviation; no gate is loosened to pass it.

### 13-13 The output and state contract, completed (review 13)

- §8.3 adds: L_KQ's and L_TQ's books (unlabelled); S's parent-interval increments and the share of intervals where δu and δc are both
  below the floor (W4b-2l §12-2); the capture split; each arm's capped and uncapped exchange books and the mismatch counts; the carry
  shares s_Q; the phase table of §13-5; the prediction scores. P has no fate: §6.3's pathway table reports P's fill-water label only.
- E1 requires Z3c and Z6 to pass on every pair, not only to be recorded.
- **The states:** missing or corrupt required evidence gives "incomplete"; a clause whose population cannot be evaluated gives "not
  read"; an evaluated clause that fails gives "not supported under this rule".
- **Z9 is not part of E1.** A Z9 failure makes that family's items "unmapped (identity)" and is a P1 miss. The inventory requires every
  OBS item to be mapped or named with a reason; the record reports the mapped share, and does not call the localization complete when
  items stay unmapped.

### 13-14 The details (review 14)

- F1: `gap_m3` is a chunk scalar, not per row; the archived `exchange_rate` is the sum over the rows of `accepted`.
- F1: Q − C_id matched by the canonical identity within 0.6 µd gives 3,159 samples, not 3,148, and the largest offset is 0.75 µd. Matched
  samples use W4b-2u's convention: |t_X − t_Y| ≤ 1e-6 d (`TIME_TOL_D`), on the stored floating values.
- B and every refusal before a stage starts (a preflight refusal) also write the start and end times and a structured attempt record.
- **The power and the assertion control the launch.** Each stage reads the power source and its caffeinate assertion when it starts. If the
  source is not "AC Power", is unknown, or no assertion holds for its process, the stage refuses with an attempt record, unless a logged
  deviation with Arik's authorization names that launch.
- B's hashes before and after its tests show an unchanged closure at the two ends only. They do not prove that no transient edit occurred;
  the no-edit rule (§1) is separate conduct.

### 13-15 The order

This amended registration (committed) → the build (the tests of §8.2 and §13-12 first, then the code) → B → G → Z → L → S → the record →
Codex's landed review → Arik's call.

**12-2. A scratch run of B's cold discovery before B (logged 2026-11-14, before it runs).** B fails if the cold discovery opens a file
outside the archive root that is in none of §13-7's classes. Before B, I run the same discovery (`w4b2p.py --discover`, in a fresh
interpreter with the hook on from its first line) on the real archive, into the session scratchpad, not into `~/parflow-runs/w4b2p/`. It
loads every arm and runs W4b-2u's comparison reader, so differences between arms are computed inside that reader, as in TI (§13-12). I
display only the counts of each class of opened files, the unclassified paths, and the errors. No fate, label, share or decision is
computed. A finding is logged here before B, and a code change that it needs is made with a test first.

*Result (2026-11-14, before B):* no finding. The discovery opened 14,682 archive files (none without a hash; 14,293 under `w4b2u`, 277 under
`w4b2k`, 84 under `w4b2v`, 9 under `w4b2l`, and 4, 4, 3, 3, 2, 2 and 1 under `w4b2n`, `w4b2z`, `w4b2j`, `w4b2s`, `w4b2c`, `w4b2q` and `w4b2w`),
912 files of the Python environment, 53 bytecode caches of closure sources, one closure file, and two named system files
(`/usr/share/zoneinfo/UTC`, `/System/Library/CoreServices/SystemVersion.plist`); no other file and no error.

**12-3. L failed at its units check: my implementation defect (logged 2026-11-14 after L failed, before any continuation; a continuation
is a post-failure amendment and waits for Arik's call).**
- **What ran.** B (07:25–07:30, on AC; 138 tests pass; the closure unchanged and clean; 14,682 archive inputs), G (pass: 14,259 inputs by the
  directory digests, 375 by B5's manifest, 31 by the supplement's inventory, 12 by the frozen hashes; 5 bound at G only, the five files that
  Codex's W4b-2l review named) and Z (all six arms pass; 74 halves read) are written.
- **What failed.** L ran its readings and stopped at its own check that every numeric field carries a unit (§13-13): "numeric fields without
  a unit: ['assertion_pids', 'cpu_count']". These two fields are in the power record that each stage carries (W4b-2u's caffeinate helper
  writes the asserting process ids and the CPU count). The toy's power fixture lacks them, so the tests did not exercise them. L wrote no
  record. It had already written its arrays file (`W4b2p_L_arrays.npz`, 311 MB), because it writes the arrays before the check, and it
  left a failure attempt record. I have not opened the arrays and have read no reading: the log shows only each comparison's read state.
- **The cause.** My units table omits the conduct fields of the power record, and L writes its arrays before its last check.
- **Arik's call (2026-11-14): "Fix, rerun as attempt 2".** A post-failure amendment of the implementation, not of a registered rule:
  1. The units table lists the power record's conduct fields (`assertion_pids`: process ids; `cpu_count`: a count). The rule "every
     numeric field carries its unit" is unchanged.
  2. L writes its arrays only after every check has passed (the units check and the read check), so a refusal or a failure leaves no
     output but its attempt record.
  3. Attempt 2 runs in a fresh directory, `~/parflow-runs/w4b2p/attempt2/`, with the same record names (`W4b2p_B`, `W4b2p_G`, `W4b2p_Z`,
     `W4b2p_L`, `W4b2p_summary`); every record holds `attempt` = 2. The driver changes, so attempt 2 starts with a new B bound to the
     new git HEAD. The first attempt's B, G and Z, its orphan `W4b2p_L_arrays.npz` and its attempt record stay in `~/parflow-runs/w4b2p/`
     as historical records; no stage of attempt 2 reads them.
  Tests first: T25 (a power fixture with the real helper's fields passes L's and S's units checks), T26 (a units failure leaves no arrays
  file and no L record), T27 (attempt 2's directory and the attempt field). The record of the package reports both attempts.

**12-4. Attempt 2's S failed at its units check: my implementation defect (logged 2026-11-14 after S failed, before any continuation; a
continuation waits for Arik's call).**
- **What ran (attempt 2, `~/parflow-runs/w4b2p/attempt2/`).** B (141 tests pass; the closure unchanged and clean), G (pass; the same binding
  counts as attempt 1), Z (all six arms pass; 74 halves read) and L (written: R reproduces W4b-2l, both OBS lists match the supplement, both
  dense mappings read) are written.
- **What failed.** S stopped at its own units check: "numeric fields without a unit: ['diff', 'dt_arm', 'dt_base', 'hi', 'lo', 't_arm',
  't_base', 'width']". These are the fields of the carried events (the supplement's `events_W3`, §11): the event times on the base and on
  the arm, their difference, the two arms' sampling intervals, the bracket's bounds and its width, all in d. The toy's events lack them, so
  the tests did not exercise them. S wrote no record and left a failure attempt record. Its decision was computed in memory only; I have not
  seen it (the log holds only the failure).
- **The cause.** My units table omits the carried events' fields (and the events' budget `b` is in d, while an OBS item's `b` is in its own
  unit).
- **Arik's call (2026-11-14): "Fix, rerun as attempt 3".** A post-failure amendment of the implementation, not of a registered rule: the
  units table lists the eight event fields with the unit d, and the description of `b` covers an event's budget (d) beside an OBS item's
  (its own unit). Attempt 3 runs B to S in `~/parflow-runs/w4b2p/attempt3/`, each record holding `attempt` = 3. Attempts 1 and 2 stay as
  historical records. Tests first: the toy's events carry the real event fields, and T28 checks that S carries them with their unit; T27
  names attempt 3.
- **A scratch units check before attempt 3 (logged 2026-11-14, before it runs).** In memory, from attempt 2's records, I assemble S's
  record with the amended units table and print only the list of numeric fields without a unit (and L's, from attempt 2's L). The decision,
  the clauses, the shares and the predictions are computed in memory by the same code but are not printed or inspected. Nothing is written
  to the archive.
  *Result:* no field without a unit in S's record (with its pathway table and qualifiers) or in L's record. Nothing was printed but the two
  empty lists.
