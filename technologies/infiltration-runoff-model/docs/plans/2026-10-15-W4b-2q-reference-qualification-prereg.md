# W4b-2q pre-registration — the reference qualification: the resolved reference's step halved at the tight tolerance (R4), the represented host qualified at fixed forcing and on a common prescribed schedule, the represented fill system's host boundaries metered by sign, and the comparison's success criteria declared before any run

**Date:** 2026-10-15, registered before any build or run.

**Parent:** the W4b-2a record's §10.7, steps 2 and 3, which integrate Codex's W4b-2a review
(`validation/sanity/W4b-2a_critical_review__2026-10-15.md`, "Practical sequence" 2–3):
- "Register reference qualification next. Run the proposed R3 settings with the step halved. Also qualify the
  represented host on a common prescribed chunk/forcing schedule, retaining the baseline comparison. Keep host-tolerance
  effects distinct from adaptive coupling schedule changes. Archive host boundary fluxes and local balances needed above
  during these runs, so qualification also closes the transfer-accounting gap. If isolation is needed, replay selected
  saved host states with fixed forcing before a full coupled sensitivity run."
- "Declare success criteria before these runs. Choose absolute and relative tolerances for the intended observables —
  inventory, event timing, matched boundary transfers and external outflow. The current difference/3 screen diagnoses
  whether a disagreement is numerically distinguishable; it is not an acceptance tolerance. Small disagreement should
  not demand unbounded refinement. Missing comparability must not be converted into a numerical pass."

**Approved by Arik 2026-10-15:** "Please proceed", on the integration's report, which asked whether to register the
reference qualification next. Nothing is built or run until Arik has reviewed this registration.

**Status:** FINAL when committed. Deviations go in §10 before the affected gate or reading is evaluated. §10 deviations 1–3
were logged before the readings they affect. **Landed 2026-10-15** (`validation/sanity/W4b-2q_reference_qualification__2026-10-15.md`):
- **Gates.** B passed as registered, though with deviation 3's wrong first-step rule in both code and test. R-I1 passes.
  H-I1 is bit-identical on 80 / 80, H-I2 passes on 80 / 80, M-I1 / M-I2 pass, and C-I1 is exact (C1 = K_fo on all 80
  chunks).
- **R4 qualifies on every observable** (|R4 − R3| ≤ 0.198 τ).
- **The represented host's −16.07 L residual is its tolerance** (×0.01: −0.081 L), and it sits in the wetting soil (c_R
  0.064 L).
- **The represented side is "qualified at ×1"** except the free water and depth at 0.167 d and the downstream exit from
  0.208 d, which are "×0.01 only".
- **The metered T_rep is all land surface** (rain 118.74 + run-on 215.10 L at t_a).
- **The common partition.** Totals agree within τ, but the paths do not: the resolved side has 82 L of subsurface side and
  bottom intake, the represented 0.09 L.
- **Predictions.** 14 hit; P11 (3 flagged chunks) and P13 (ΣV at 0.167 d) miss.
- **Next:** Arik's call (record §8).
- **Codex review integrated 2026-10-15** (record §10; the note at the end of this file). No gate, reading or prediction
  changed. Next: a bounded contact-transition diagnostic (record §10.7), Arik's call.

**Label.** W4b-2q ("the reference qualification"). **FO only, [0, t_b].**
- One resolved native run (R4). Host-only replays of archived chunks. Two coupled runs on a prescribed schedule. Replays
  of those runs' accepted chunks, to meter them.
- No represented or resolved construction changes. No deck change: R4 uses the deck's existing knobs (`PF_TOL`,
  `PF_FRAME_MULT`).
- No W4b-2r or W4b-2a gate, reading or prediction is re-read or re-scored. W4b-2r's "disagrees" stands; W4b-2 does not
  pass and W5-i is not readable; both stand.
- **No remedy is chosen here.**

**Inputs, read only:**
- `~/parflow-runs/w4b2c/K_fo/` (every accepted host run, its key database and inputs; `coupled.npz`; the checkpoints)
  and `W4b2c_K_fo.json`;
- `~/parflow-runs/w4b2r/` (R1–R3, `W4b2r_{R,E,review}.json`);
- `~/parflow-runs/w4b2a/` (`W4b2a_{A,review}.json`).

**Output:** `~/parflow-runs/w4b2q/`.

## 0. What this package is

W4b-2a set a comparison contract and read the baseline under it. Its Codex review established two things the
construction package cannot proceed without:
- **Neither side's numerics is qualified.**
  - R3 is an unqualified primary reference: its step sensitivity at the tight tolerance is untested.
  - The represented host carries a −16.08 L domain residual at t_a. The residual is a screening allocation, not an error
    bound, and its effect on the compared quantities is unknown.
- **The represented fill system's host boundaries are not metered.** Its intake T_rep is a balance-inferred remainder,
  so T and L are provisional, and the transfer classes cannot be matched to the resolved fill's.

**This package answers four questions, each with a registered reading:**
- **Q1. Is the resolved reference adequate for each contract observable?** R4 = R3's tolerance (1e-8) with R2's halved
  step and frames. Its difference from R3 is the step's error estimate at the tight tolerance (§2.1).
- **Q2. Is the represented host's residual its nonlinear tolerance, and does it move the compared observables more than
  the comparison can tolerate?** Two isolations:
  - **H**, at fixed forcing: every accepted K_fo chunk replayed from its archived start state, with its archived
    forcing, at the registered tolerance, at tolerance × 0.01, and at × 0.01 with the native step halved (§2.2);
  - **C**, coupled on a common prescribed schedule: K_fo's own chunk lengths at tolerance × 1 and × 0.01, so the
    tolerance's effect is not mixed with an adaptive schedule change (§2.3).
- **Q3. What do the represented fill system's host boundaries carry?** Every face and surface edge of the fill system's
  host part, metered by sign at every native step of the replays. This gives a metered decomposition of T_rep, and a
  boundary partition common to both sides (§3).
- **Q4. The success criteria.** The comparison tolerances for the construction package and the qualification rule are
  declared here, before any run (§4).

**What it establishes:**
- per observable, whether each side's numerical error is small against the comparison tolerance;
- the represented residual's dependence on the host tolerance and step, isolated from the coupling;
- the represented fill system's metered boundary transfers, and a common gross and net transfer metric;
- the baseline under the common partition (measured, not gated).

**What it does not:**
- the spatial (grid) convergence of either side;
- the represented coupling schedule's convergence (the chunk lengths are held fixed, not refined);
- a tolerance tighter than 1e-8 on either side;
- whether the represented construction is right;
- any remedy.

### 0.1 Facts read at registration (NOT predictions)

**F1. K_fo to t_b** (`coupled.npz`, the host ledger rows, the accepted runs' logs):
- 80 chunks: 71 of 0.003472 d, 5 of 0.020833, 2 of 0.001736 (chunks 62 and 68, each halved once by the interface loop),
  1 of 0.004066 and 1 of 0.016767.
- Every accepted host run is attempt 0 at ResidualTol 1e-6. There are 366 native steps in the 80 accepted runs (2–10 per
  run), and 212 host evaluations (the interface loop's iterates).
- fb_flag 0 on every chunk.
- Wall time: 838 s for all 106 chunks, of which the host's own runs took 65 s.
- The host's resid_ss sums to −16.0747 L to t_a and −16.3341 L to t_b, which is the represented domain residual.

**F2. Every accepted host run is archived with everything needed to re-execute it** (`rows[k]["name"]` = `c{k:04d}r{n}a0`):
- its key database `<name>.pfidb`;
- its start and end states (`press` / `satur` `.00000` / `.00001`);
- its EvapTrans field when the chunk has one (`src{k:04d}r{n}.pfb`: the contact's placement and the capture sink);
- the shared `fbx` / `fby` / `fbz`, `slope_x` / `slope_y` and `manning` fields.

Its initial condition is the previous accepted run's `press.00001` (chunk 0: Constant −150 m). The host grid is 12 × 20 × 48
(dx 0.25, dy 0.2, dz 0.0625), on one rank. The top boundary is OverlandFlow, with the rain as its constant value (−0.5 m/d
raining, 0 dry).

**F3. The host's chunk run** (`parflow_host.run_chunk`, `build_host_run`):
- StopTime = DumpInterval = MaxStep = the chunk length;
- InitialStep = the carried last step;
- Growth 1.3;
- one dump per chunk.

ParFlow dumps every |n| steps when DumpInterval is negative (`keys.rst`, TimingInfo.DumpInterval).

**Not a fact: my expectation, which H-I1 tests.** The archived run's only dump is at its stop time, so a step-count dump
should leave the step sequence, and so the solution, unchanged.

**F4. ParFlow's printed fluxes** (`nl_function_eval.c`):
- `PrintVelocities`: the Darcy flux on every face.
- `PrintQxOverland` / `PrintQyOverland` print `ke_` / `kn_`, the east and north surface-edge fluxes of each cell (lines
  1650–1655). The residual's overland term is dt·dy·(ke − kw) + dt·dx·(kn − ks) in volume.
- The top face's printed velz under OverlandFlow is (bc·h + q_overlnd/dt)/h (lines 1677–1687). That is the rain plus the
  pond's change and the surface divergence per unit area: the infiltration into the top cell's subsurface. The resolved s
  (W4b-2r's `top_in`) is the same velz.

**F5. The coupler** (`Coupler.run`): `schedule=` forces the chunk lengths. It requires `on_limit` ≠ "halve" (a forced
chunk cannot be halved; coupler.py 1674–1680). W4b-2c's K used `on_limit` "halve", `max_halvings` 2.

**F6. The represented fill system's host part** (`w4b2.v4_cfg("loam", "rc_fo")`, W4b-2a record §3.8 and §10.3):
- the M26 top cells (47, j, 6) and the sealed cells (43–46, j, 6), for j = 0–18;
- `liner_mult` 1e-6 on every face between a sealed and an unsealed cell;
- the top cells open on their x-faces to (47, j, 5 | 7), along the trench, and across 18 | 19 into (47, 19, 6).

The contact's exchange is placed in the band soil cells (43–46, j, 5 | 7), which are outside that part. Its wet fraction
is 1 on rows 3–16 in 11 of 80 chunks, where its wet area includes the layer-47 sides (`W4b2a_review.json`).

**F7. The resolved runs** (W4b-2r record §2):
- R1 (tol 1e-6, fm 9) 102 s; R2 (1e-6, fm 18) 183 s; R3 (1e-8, fm 9) 146 s.
- The deck's MaxStep is the dump interval, and its InitialStep is dump / 20 (`PF_SUBSTEPS` 20). `PF_FRAME_MULT` 18 halves
  both, and the frame interval with them.
- R3's domain residual is −1.720 L at t_a, and its fill closure ≤ 0.115 L.

**F8. The tolerance conventions:**
- The plan's convention is ±10 % on volumes. W4b-2r's timing tolerances add the represented quantum (its §3.3: onset
  0.10·t_res + 0.003472 d; depletion 0.10·(t_res − t_a) + 0.020833 d).
- W4b-2c's K10 (`tol_p` / 10) read FO's interface tolerance as "stable": K10 against K is 1.3e-4 of the cumulative
  exchange (registered 1 %). It is not re-tested here.

## 1. Stages and order

**B → (R, H) → C → M → E → summary.** R and H are independent and may run in parallel.

**Stops:**
- **B fails** → stop; nothing native runs.
- **R4 incomplete** (R-I1) → the resolved qualification is "not read". H, C and M continue.
- **H-I1 or H-I2 fails** → the meter is not the archived trajectory, or it does not close on the archived ledger. H's
  metered readings and M are not read. C runs and is read on the contract, unmetered.
- **C1 does not reach t_b** → C2 is not run. Its control would be missing.
- **C2 does not reach t_b** (stall, or its wall cap) → it is read on the endpoints it reached. The rest are "not
  reached".

Each stage writes one JSON and refuses to overwrite it. Run directories are fresh. Long stages run under
`caffeinate -s -i`.

## 2. The arms

### 2.1 R: the resolved step halved at the tight tolerance

**R4:**
- the banked FO deck, run as R1–R3 were (`w4b2r.run_env`'s environment, `PF_SUBSTEPS` 20, one rank), on [0, t_b];
- with `PF_TOL` 1e-8 and `PF_FRAME_MULT` 18;
- tag `…_sd0.249984_rd0.124998_tol1e-8_fm18_h3_g48x20x48`.

It halves R3's MaxStep, InitialStep and frame interval together, as R2 did R1's.

### 2.2 H: the represented host at fixed forcing (K_fo's 80 accepted chunks, each replayed alone)

**The replay.** Each chunk k:
- loads its archived key database;
- changes only the keys stated below;
- stages its archived inputs (the IC file, the EvapTrans file, the barrier, slope and Manning fields) into a fresh
  directory;
- runs ParFlow on one rank.

Every replay starts from K_fo's archived start state, so each chunk's difference is **local**: nothing accumulates. There
is no ladder: a replay that does not complete its chunk is recorded "stalled", and its terms are "not read".

| arm | ResidualTol | InitialStep / MaxStep | DumpInterval | prints |
|---|---|---|---|---|
| **H1** (identity + meter) | archived (1e-6) | archived | −1 (every native step) | velocities, qx / qy overland, plus the archived prints |
| **H2** (tolerance) | archived × 0.01 | archived | −1 | as H1 |
| **H3** (step, at the tight tolerance) | archived × 0.01 | archived / 2 | −1 | as H1 |

- H2 − H1 is the host tolerance's local effect.
- H3 − H2 is the host step's local effect at the tight tolerance. That mirrors R3 − R1 and R4 − R3.

### 2.3 C: coupled, on a common prescribed schedule

**Both arms run W4b-2c's K exactly as K ran,** from t = 0 to t_b:
- WL + M34 (`correction_wall` "capped");
- `wet_gain_diag`;
- the controlled rain schedule;
- iterates and checkpoints archived.

They differ from K in three ways only:
- the chunk lengths are forced: `schedule` = K_fo's 80 chunk lengths to t_b, each `ph.rnd` of the archived difference,
  tiling [0, t_b] on the host clock;
- `feedback` = K's, with `on_limit` "flag", the only change the schedule requires. A chunk at the interface loop's limit
  is booked flagged, not halved;
- the host tolerance:
  - **C1:** `host_tol_factor` 1.0 (the control, on K_fo's own schedule);
  - **C2:** `host_tol_factor` 0.01.

`stop_flagged` 3 as K. Soft wall caps: C1 45 min, C2 120 min.

- C1 − K_fo is the forced schedule's effect: it is identical on chunks 0–61, and the halving path differs at 62 and 68.
- C2 − C1 is the host tolerance's accumulated effect, with feedback, on a common schedule.

### 2.4 M: the meter on C1 and C2

**H1's construction applied to C1's and C2's accepted chunks,** each at its own arm's tolerance. Gated as H1 is, against
that arm's own archive (M-I1, M-I2).

## 3. The meters

### 3.1 The represented host meter (per native step s of chunk k, from the replay's dumps)

**Per cell:**
- the storage, θ_s·S·V plus the specific-storage term, as the host ledger forms it (`storage_of`,
  `specific_storage_change`);
- the pond, max(p_top, 0)·dx·dy;
- the sources: `evaptranssum`, against the EvapTrans field × dt_s;
- the rain: the top BC value × dx·dy × dt_s;
- the domain boundary's overland outflow (`overlandsum`).

**Per face:**
- the subsurface faces: velx / vely / velz × the face area × dt_s, split by sign;
- the surface edges: `ke_`·dy·dt_s and `kn_`·dx·dt_s, split by sign;
- the top face: velz × dx·dy × dt_s (the infiltration, F4), split by sign.

**Integration:** the sum over native steps of each step's end flux × its dt. That is the implicit Euler step's own transfer,
not a quadrature.

**Closure per cell and step:** c = ΔS + ΔPond − (in − out) − sources, with sign ΔS − (in − out), as the fill closure.

**The region R** (F6's host part), per row j and in total. Its boundary classes:

| class | the represented faces | sign split |
|---|---|---|
| (i) the land surface | the rain on the top cells; the top cells' surface edges on R's boundary (the x-edges 5 \| 6 and 6 \| 7; y = 0 at row 0, from `overlandsum`). The top-face infiltration is reported beside it | per edge, per step |
| (ii) the layer-47 sides | the top cells' x-faces (47, j, 5 \| 6) and (47, j, 6 \| 7); plus the contact's area share on the layer-47 sides (§3.3) | per face, per step; the contact per chunk |
| (iii) the band sides and the bottom | the contact's remainder (§3.3); the sealed cells' liner faces (x and bottom) | as (ii) |
| (iv) the downstream end 18 \| 19 | the network's outlet Q (external); the top cell's subsurface face and surface edge into row 19; the sealed liner face | per face, per step; Q per chunk |
| (v) internal j \| j+1 (j = 0–17) | the network link; the top cells' y-faces; the surface y-edges; the sealed y-faces | per face; reported per face, cancels in the total |

The region's closure is c_R = Σ over R's cells of c, per row and in total.

**The metered T_rep.** With the network books (ΔV = I − A − Q) and the pending (Δpending = capture − I), W4b-2a's T_rep =
ΔP + A + Q is exactly:

T_rep = (i) net + (ii) net (host faces) + (iii) net (liners) + (iv) net (host faces and edge) + c_R + the network books' residual

That is an identity (a B test). Every term except c_R is now metered. c_R is the region's numerical residual, measured; the
network books' residual is ≤ 5.2e-14 m³ per chunk (W4b-2a A-I3). A positive c_R is storage gained beyond the metered
inflows, which T_rep, being derived from storage, counts as intake.

### 3.2 The resolved partition meter (R1–R4 frames; the right-endpoint rule primary, the trapezoid beside)

| class | resolved faces | sign split |
|---|---|---|
| (i) | the fill strip's top-face velz (W4b-2r's s), plus the change of the strip's pond (W4b-2a's `pond_row`) | per cell, per frame |
| (ii) | bin L47 of the fill's side faces | per face cell, per frame (`q_pos` / `q_neg`) |
| (iii) | bins L46–L43 and the bottom | as (ii) |
| (iv) | the y-face 18 \| 19, all fill layers | per face cell, per frame |
| (v) | y_j, j = 0–17 | per face cell, per frame |

The classes sum to W4b-2r's meters exactly (s, a, y), which is a B test. The fill closure is W4b-2a's.

### 3.3 The represented contact's allocation

**The contact's booked exchange per chunk and segment, split into two classes** by `wet_share_L47` (W4b-2a):
- (ii), the layer-47 side area's share;
- (iii), the remainder.

Its direction comes from the directional books (W4b-2r §12.6). It is labelled **"allocated by area under the lumped law's
single flux density"**, not metered on a face.

### 3.4 The common partition and its metrics (both sides, every endpoint, per row where the class is per row)

**Per class:** the gross in, the gross out (each split by sign before aggregation) and the net.

**Combined:**
- the **common intake** T_c = (i) net + Σ over (ii)–(iv) of the gross in;
- the **common exit** X_c = Σ over (ii)–(iv) of the gross out (the represented Q in (iv));
- the net, T_c − X_c.

Each side's fill-system inventory change closes this, up to its closure:
- represented: ΔP = T_c − X_c + c_R + the network books' residual;
- resolved: ΔW = T_c − X_c + its fill closure (sign ΔW − (in − out), W4b-2a's).

**Comparability:** these classes are comparable by construction, with the contact allocation labelled. W4b-2a's own A,
gross and T / L items keep their §10.2 flags.

## 4. Success criteria (prospective; declared before any run)

### 4.1 The comparison tolerances τ (the construction package's rep-against-res tolerances; not applied as gates here)

| class | observable | τ |
|---|---|---|
| inventory, total | ΣP against ΣW; ΣV against ΣF | max(0.10·\|res\|, 2 L) |
| inventory, per row | P_j against W_j; V_j against F_j | max(0.10·\|res_j\|, 0.1 L) |
| depth | per row; the mean | max(0.10·d_res, 5 mm) |
| timing, onset | E1 and E2 per row; the first and median rows | 0.10·t_res + 0.003472 d |
| timing, depletion | E1 and E2 per row, depleting on both sides in (t_a, t_b] | 0.10·(t_res − t_a) + 0.020833 d |
| matched transfers, total | class (i): net; classes (ii)–(iv): gross in, gross out, net; T_c; X_c | max(0.10·\|res\|, 2 L) |
| matched transfers, per row | classes (i)–(iii) | max(0.10·\|res_j\|, 0.1 L) |
| external / downstream exit | class (iv): gross out | max(0.10·\|res\|, 2 L) |

**Where the numbers come from:**
- the 10 % is the plan's volume convention;
- the 2 L total floor is W4b-2r's T3;
- the per-row floor is 2 L / 19, rounded to 0.1 L;
- the 5 mm depth floor is 0.1 L of resolved free water in a row (0.1 L / (N_F·w·L) = 5.2 mm, rounded down);
- the timing tolerances are W4b-2r's T1 and T6b.

They are the plan's and W4b-2r's conventions, or derived from them. **Disclosure:** W4b-2a's baseline has been read. No
number here was chosen or changed in view of it.

Class (i) is compared on its net only. Its sign split is per surface edge on the represented side and per top-face cell
on the resolved side, which is not a common partition.

A tolerance applies only where the observable is comparable (W4b-2a record §10.2). **"Not comparable" is never read as a
pass.**

### 4.2 The qualification rule (this package's readings)

**The error estimates,** for an observable q at endpoint e:
- **resolved:** e_res = |R4 − R3|, the step halving at 1e-8. The closure term for every fill inventory and transfer is
  R4's fill closure (per row or total).
- **represented:** e_rep = max(|C2 − C1|, |C1 − K_fo|), the host tolerance on a common schedule and the forced schedule.
  The closure term:
  - for P and the classes (i)–(iv), T_c and X_c: |c_R| from H1 or M on the arm read (per row or total);
  - for V, the depth and A, which the network books: the network books' residual.
- **events:** e is in time, and has no closure term.

**The categories:**
- **"qualified"** when e ≤ τ/3 and the closure term ≤ τ/3.
- **"not qualified on ⟨step | tolerance | schedule | closure⟩"** otherwise, naming each term that exceeds τ/3.
- **"not comparable"** where §4.1 does not apply.
- **"not read"** where an arm did not reach e.

**The represented side has three outcomes:**
- **"qualified at × 1"** when e_rep and K_fo's own c_R (from H1) both ≤ τ/3: the construction package may run at the
  registered host tolerance;
- **"qualified at × 0.01 only"** when |C2 − C1| > τ/3, but |C1 − K_fo| and C2's |c_R| are both ≤ τ/3;
- **"not qualified"** otherwise.

**The resolved reference** for the construction package is R4, with e_res as its error estimate.
- This assumes first order in the step (implicit Euler). A single halving cannot demonstrate the rate. Under first order,
  R3's own error is ≈ 2·e_res.
- The tolerance below 1e-8 is not tested. R4's closure is its visible tolerance effect.

**Bounded refinement:** no further refinement is run in this package. A "not qualified" observable is excluded from the
construction package's gated set unless that package registers its own refinement for it.

### 4.3 The baseline reading (reported, not gated)

On every observable that is comparable and qualified on both sides:
- K_fo against R4;
- C2 against R4, where the represented side is qualified at × 0.01 only.

Each reads "within τ" or "outside τ". It informs the construction package's design. It passes or fails nothing.

## 5. Gates and readings

### 5.1 B (tests first)

**`tests/test_w4b2q.py`, written before the code:**
- **U1, the replay builder:** from a key database, only the keys §2.2 names change, and the staged inputs are exactly its
  FileName keys plus the IC file.
- **U2, the host meter on a synthetic state:** the per-cell storage, pond, sources and rain; faces and edges by sign; the
  region classes. A conservative synthetic step closes to 0, and a 1 mL imbalance appears in its cell.
- **U3:** the domain sum of the cell closures equals −resid_ss (the ledger's sign is in − out − ΔS) plus the subsurface
  boundary outflow, which the ledger does not book.
- **U4:** the metered T_rep identity (§3.1) on a synthetic represented chunk series.
- **U5, the resolved partition meter on synthetic frames:** by sign per face cell, and the classes sum to W4b-2r's s, a
  and y exactly.
- **U6:** the contact's allocation per chunk (§3.3), directional.
- **U7, the prescribed schedule:**
  - from K_fo's times: 80 lengths, the F1 counts, tiling [0, t_b] on the host clock;
  - the coupler accepts it with `on_limit` "flag" on a mock host, and refuses "halve".
- **U8, the τ functions and the qualification categories** (§4), events in time.
- **U9:** the identity gates' arithmetic (H-I1, H-I2, C-I1, M-I*).
- **U10:** the stages' refusals and stop rules.
- **U11, the readers given a run directory:**
  - W4b-2a's represented reader, given K_fo's directory, reproduces `W4b2a_A.json`'s represented values exactly (its
    default is unchanged);
  - the resolved domain-budget reader, given R3's run, reproduces W4b-2a's R3 budget exactly.
  - Skipped when the archives are absent.

**The suites:** the network suite and `parflow/cases`, as in W4b-2a's B.

**B passes** when U, network and cases all pass.

### 5.2 Identities (gates)

- **R-I1:** R4 complete on both phases; every endpoint is a frame; every frame after t = 0 has a velocity field.
- **H-I1, per chunk:** H1's final state equals the archived end state, with max |Δp| ≤ 1e-12 m. Whether it is exactly 0
  is reported. Also:
  - Σ_s `overlandsum`_s and Σ_s `evaptranssum`_s equal the archived chunk's files (≤ 1e-12 relative);
  - H1's step table equals the archived log's.
- **H-I2, per chunk:** the meter's domain balance reproduces the archived ledger row.
  - Its storage (with Ss), pond and source terms each equal the row's, within 1e-9 m³.
  - Σ over cells and steps of c (sign ΔS − (in − out)) equals −resid_ss plus the subsurface boundary outflow, within
    1e-9 m³ + 1e-9 × the chunk's rain volume. The ledger books no subsurface boundary outflow; the host's `subsurf_out`
    is 0.000 L at every endpoint (W4b-2a §3.5).
- **M-I1 and M-I2:** H-I1 and H-I2 on C1's and C2's archives.
- **C-I1 (reported, not a stop):** C1 equals K_fo on chunks 0–61 (V_seg, the exchange, the host state at chunk ends; max
  |Δ| ≤ 1e-12).

### 5.3 Readings (all measured; the qualification categories by §4.2)

- **R:** the W4b-2a contract's observables on R4 (its readers, unchanged), and §3.2's classes on R1–R4. e_res per
  observable, with its category.
- **H:**
  - Σ resid_ss (H1, H2, H3), to every endpoint;
  - per chunk, the end-state differences (H2 − H1, H3 − H2) in R's storage and pond and in the domain storage;
  - the cell-closure map (where the residual is, by layer and column band).
- **C:**
  - the contract's observables on C1 and C2 (W4b-2a's represented reader, given the arm's directory);
  - C-I1, the flagged and stalled chunks, the domain residuals;
  - e_rep with its categories.
- **The metered decomposition:**
  - T_rep = (i) + (ii) + (iii) + (iv) + c_R, on K_fo (H1), C1 and C2 (M), per row and in total;
  - c_R against the domain residual.
- **The common partition (§3.4):** both sides, every endpoint.
- **The baseline reading (§4.3).**

## 6. Predictions (registered; separate from the readings)

- **P1.** B passes as registered on its first reading.
- **P2.** R4 completes and R-I1 passes.
- **P3.** R4 qualifies (e_res ≤ τ/3, closure ≤ τ/3) on ΣW, ΣF, the mean depth and A, at every endpoint from 0.167 d.
  - At 1e-6 the halving R1 → R2 moved ΣW ≤ 0.15 L, and T by 2.4 L, which is mostly tolerance. At 1e-8 that part is gone.
- **P4.** R4 against R3: E1 onsets differ by ≤ 2 R3 frames (0.0014 d) on ≥ 17 of 19 rows.
- **P5.** H-I1 passes on all 80 chunks, bit for bit (max |Δp| = 0).
- **P6.** H-I2 passes on all 80 chunks.
- **P7.** H2's |Σ resid_ss| to t_a is ≤ 3.2 L: at least 5× smaller than H1's 16.07 L, so the host residual is its
  nonlinear tolerance. (R1 → R3 cut the resolved residual 8.3×.)
- **P8.** H1's |c_R| at t_a is ≤ 4 L (≤ 25 % of the domain residual). The residual lies mostly outside the fill system,
  in the wetting soil, not in the saturated top cells.
- **P9.** H3 − H2: the per-chunk differences in R's storage and pond, summed in magnitude to t_b, are ≤ 0.5 L. The host's
  step is not a leading error at fixed forcing.
- **P10.** C-I1 holds: C1 equals K_fo bit for bit on chunks 0–61.
- **P11.** C2 reaches t_b within its cap, with ≤ 2 flagged chunks.
- **P12.** C2's domain residual at t_a is ≥ −3.2 L.
- **P13.** The represented inventories ΣP and ΣV, and A, are "qualified at × 1" at every endpoint from 0.167 d.
- **P14.** On K_fo at t_a, the surface class's net less the rain on the top cells (the overland run-on) is ≥ 75 % of L_rep
  (211.53 L).
  - The side soil at layer 47 is at p ≥ −0.054 m from 0.083 d and p ≥ 0 from 0.125 d (`W4b2a_review.json` states), so
    the subsurface gradient through class (ii) is small. The run-on carries the lateral intake.
- **P15.** On K_fo, class (ii)'s host faces are net outward at 0.083 and 0.125 d, where L_rep < 0: the dry side soil
  draws the top cells.
- **P16.** Costs:
  - R ≤ 10 min;
  - H ≤ 15 min;
  - C1 ≤ 30 min;
  - C2 ≤ 90 min;
  - M + E ≤ 20 min.

## 7. What comes out, and the decisions it feeds (each Arik's call)

- **The resolved side:**
  - **R4 qualified on the core observables** (the inventories, the net transfers by class, the onsets) → the
    construction package compares against R4, on those observables.
  - **Not qualified on some** → those are excluded from its gated set, or a second halving is registered for them only
    if they are decision-critical.
- **The represented side:**
  - **"qualified at × 1"** → the construction package runs at the registered host tolerance;
  - **"at × 0.01 only"** → it runs at × 0.01;
  - **"not qualified"** → the host's numerics are repaired or qualified first, and no construction comparison is gated
    on the affected observables.
- **The metered partition:** it specifies the construction package's side / bottom / top partition from the measured
  active paths (class (ii)'s host faces against the contact's layer-47 share; class (iv)'s exits). Contact, storage,
  capture and outlet are not tuned together to recover an aggregate.
- **The baseline reading** informs that design. It is not a target.

## 8. Costs, conduct

- **Mac, one rank per ParFlow run.** R and H may run in parallel, under `caffeinate -s -i`.
- **The estimate is ≈ 2 h of compute,** plus B's ≈ 40 min suites.
- **Fresh run directories;** each stage JSON written once.
- **Every number in the record is read from a named archive.** A registered miss stays a miss.
- **Nothing is pushed.**

## 9. Not done here

- Spatial (grid) refinement on either side.
- The represented coupling schedule's refinement (the chunk lengths are held, not halved).
- The interface loop's tolerance (W4b-2c's K10 read it).
- A tolerance below 1e-8.
- RC; the rewetting after t_b; the ladder; W5.
- Any construction change.

## 10. Deviations

**Deviation 1 (logged 2026-10-15 at the build, before B's reading and before any native run).** Facts the build read from the
code and the archive, and the definitions they force. No gate, tolerance or prediction changes.

- **(a) Class (i) on the represented side holds every surface edge of the top cells.** That is the x-edges 5 | 6 and 6 | 7,
  the y-edges j | j+1 (18 | 19 included), and the domain's y = 0 edge (`overlandsum`).
  - The registered resolved (i), s + Δpond_row, contains the strip's surface y-transfers implicitly. The resolved deck prints
    no surface-edge flux (`feature_trench_tiltedv.py` sets no `PrintQx/QyOverland`), so they cannot be split out there.
  - The only common definition is each row's whole land surface. So the represented (iv) and (v) carry no surface edge.
  - The represented surface y-edges are reported by sign beside (i). The 18 | 19 surface edge is reported separately
    (`s_down`).
- **(b) The metered T_rep identity carries two named terms that §3.1's formula left implicit.**
  - Per row, (v)'s host faces. They cancel in the total.
  - In every case, the network's booked capture plus the EvapTrans sink ParFlow applied in R. This is 0 when the capture is
    R's only source and ParFlow applied it as requested: the coupler books capture = drain × dt × area at the sump cell, the
    deviation field applies that as the top cell's sink, and `run_chunk` checks booked against requested to 1e-8 relative.
    It is measured, not assumed.
- **(c) P3 and P13 name A (the net exchange).** §4.1's τ table does not list A, and A keeps W4b-2a's "not comparable" flag
  (§3.4).
  - Its error test for these two predictions uses the matched-transfer τ: total max(0.10·|res|, 2 L); per row
    max(0.10·|res_j|, 0.1 L).
  - Its comparison stays "not comparable", and it gets no baseline reading.
- **(d) The pending at a run's last boundary.**
  - The C arms end at t_b, and a run has no chunk-start checkpoint at its last boundary. That is where W4b-2a's represented
    reader takes the pending (the `removed_prev` of checkpoint c⟨i+1⟩).
  - There, `w4b2r._ck_at` now takes the pending from the last retained record's `capture_diag_m3`. That equals the next
    checkpoint's `removed_prev` on all 105 K_fo boundaries (max |Δ| = 0, read at the build; U11).
  - Every boundary that has a checkpoint still reads it. Given K_fo's directory, the reader reproduces `W4b2a_A.json`'s
    represented values exactly (U11).
- **(e) The native step's dt.**
  - The meter integrates each step's end flux × its dt. The log prints step times and dt to 7 significant digits, and no
    output carries them at full precision.
  - So `step_sequence` rebuilds the steps in double precision from the run's own keys and ParFlow's rules:
    - `select_time_step.c` Growth: dt × 1.3, clamped to [MinStep, MaxStep];
    - `solver_richards.c`: a failed solve sets t −= dt and dt ×= 0.5;
    - the stop truncation dt = stop − t.
  - Each rebuilt step must print as the log's row does (`%e`).
  - Where the chunk has an EvapTrans source, the rebuilt dt is also checked against ParFlow's own `evaptranssum`
    (dt × source × the nominal cell volume).
  - A chunk whose steps cannot be rebuilt is reported, and integrated with the log's values.
- **(f) The represented host's y-upper patch books no subsurface flux.** It is a SeepageFace with value 0, which on a side
  face carries u = h × 0 (`nl_function_eval.c`, SeepageFaceBC).
  - The FO spike record already found the lateral SeepageFace inert (2026-07-07).
  - The meter's subsurface boundary outflow is expected to be 0. It is metered, not assumed (H-I2 includes it).
- **(g) Stages and conduct.**
  - C1 and C2 are separate stages (`--stage C1`, `--stage C2`), each with its own JSON, so C1's stop rule is read before C2
    runs. A C arm whose host stalls (an exception, not a stop rule) leaves no `coupled.npz`, and is "not read".
  - Each replay runs `$PARFLOW_DIR/bin/run <name> 1` in its own fresh directory, under the archived run's name, with its
    staged inputs.
  - R4's soft cap is W4b-2r's R cap (45 min).
- **(h) The predictions' measures, where §6 left them implicit.**
  - P4's "2 R3 frames" is twice R3's frame interval (`W4b2a_A.json`, 0.000694 d).
  - P9 sums the per-chunk magnitudes of R's total storage change and R's total pond change (each summed over the rows before
    its magnitude is taken).
  - P11's "within its cap" means no stop rule ended the run.
  - P14's run-on is (i)'s net less the rain on the top cells.
  - P15 reads the cumulative net of class (ii)'s host faces.
  - P16's "M + E" is the two stages' wall times added.
- **(i) Reader changes, with defaults unchanged.**
  - `w4b2r.rep_budget` and `res_budget` are `review_budget`'s two parts, each given a run directory.
  - `w4b2a.rep_baseline` gained `kdir=` and `endpoints=`.
  - `w4b2a.res_frames` gained an optional per-frame hook (`extra=`).
  - The W4b-2a and W4b-2r tests pass unchanged (66 / 66).
- **(j) Two literals in the new tests were corrected at the build, before B's reading.** The host clock's values are `ph.rnd`
  outputs (e.g. 0.020832999999999997), not decimal literals. This affected U7's F1 counts and U10's endpoints.

**Deviation 2 (logged 2026-10-15 after B's reading, before any native run).** A code review after B found one crash path, for a
contingency only. No gate, tolerance, prediction or B result changes.
- W4b-2a's represented reader computed the events unconditionally. For a C arm that stops short of t_b, that would have raised
  before the arm's JSON was written, losing the run's reading.
- `rep_baseline` now computes the events only when the run reaches t_b. Otherwise the bracket and quanta are None, which §5.3
  already reads as "not read" for such a run.
- K_fo's path is unchanged: it reaches t_b.
- Rechecked by re-running the W4b-2q, W4b-2a and W4b-2r tests (development, not a B reading).

**Disclosure (conduct).** After B and before the registered H stage, a smoke test ran H1's replay, meter and gates on two K_fo
chunks (0 and 20), in the session's scratchpad. After deviation 3 it was re-run on chunks 0, 20 and 62. It is not a registered reading, and nothing from it enters a stage JSON. Its
outcome is reported in the record.

**Deviation 3 (logged 2026-10-15 after the smoke test, before the registered H stage).** Deviation 1 (e)'s step rule was wrong
about the first step.
- `solver_richards.c` (lines 2079–2089) sets dt = InitialStep before the loop, and its first selection inside the loop grows
  it. So the first native step is InitialStep × 1.3, clamped. I had read the first step as InitialStep itself, and both
  `step_sequence` and U1's test reference encoded that reading, which is why B passed.
- The smoke test caught it on real logs: the first step of each chunk was unmatched, so it fell back to the log's 7-digit
  value. H-I1 and H-I2 still passed, the effect being of order 1e-16 relative.
- Both the rule and the test reference are corrected. The test was re-run as development; B's reading stands as recorded.

**Review integration (2026-10-15, after landing).** Codex's review
(`validation/sanity/W4b-2q_critical_review__2026-10-15.md`, untracked) is integrated in the record's §10.
- **No gate, reading or prediction changed.** `W4b2q_review.json` recounts the categories from E's items, reproduces the
  baseline (398 within τ, 1,299 outside) and re-scores the predictions from the stage JSONs. All equal the archive.

Notes against this prereg:
- **§4.2's second represented outcome, "qualified at × 0.01 only", does not qualify × 0.01** (record §10.2).
  - |C1 − K_fo| tests the replay of the accepted schedule, and C2's closure tests its conservation. Neither bounds C2's
    own error.
  - Its prospective reading is "× 1 fails the sensitivity screen; × 0.01 is the candidate, not qualified".
  - The registered outcomes stand.
- **§4.2's event rule reads an event absent on every represented run as agreement** (event_error(None, None) = 0). §4.3's
  baseline skips an item with no represented time (record §10.3).
  - 22 depletions, right-censored on every represented run, were omitted this way. 16 of them have delay lower bounds
    beyond τ.
  - The registered counts stand.
- **§2.3's "C1 − K_fo is the forced schedule's effect" is replay invariance** (record §10.4). C1 runs K_fo's accepted,
  already-halved schedule. Coupling-step convergence is untested.
- **§3.3's allocation takes only the values 0 and 1/7** (record §10.1). `Coupler.contacts()` sets wet = 1 when the band has
  no dry thickness. C2's three flags and K_fo's two halvings all sit at that threshold.
- **§3.4's partition is a diagnostic of functional classes,** not a calibration target (record §10.5).
