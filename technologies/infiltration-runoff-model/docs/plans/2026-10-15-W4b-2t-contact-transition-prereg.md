# W4b-2t pre-registration — the contact transition: a frozen-state sweep across U = 0, and bounded replays of the five unconverged attempts

**Date:** 2026-10-15, registered before any build or run.

**Parent:** the W4b-2q record (`validation/sanity/W4b-2q_reference_qualification__2026-10-15.md` §10.1, §10.7) and Codex's
W4b-2q review (`validation/sanity/W4b-2q_critical_review__2026-10-15.md`, untracked). This package is the review's practical
sequence step 2 (record §10.7 step 2):
- "Bounded contact-transition diagnostic. Use the three existing checkpoints and a frozen-state volume sweep to test the
  discontinuity, area ownership and dry-state accounting. State beforehand what result would support a continuity
  correction and what would leave the cause unresolved. If a correction is justified, test it alone, with identical host
  tolerance and schedule. Do not remove the historical safeguard without replacing its storage guarantee."

**Approved by Arik 2026-10-15:** "register the bounded contact-transition diagnostic next", on the reply that described it as:
sweep the trench volume across the threshold from the same saved states, recording areas, exchange and storage; replay the
stuck chunks with a fixed iteration budget; state beforehand what result would justify a fix; any fix must keep the rule's
storage guarantee.

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated.
- **Landed 2026-10-16** (`validation/sanity/W4b-2t_contact_transition__2026-10-16.md`, bf67c83): "supports a continuity
  correction"; P7 and P9 miss.
- **Codex review integrated 2026-10-16** (record §8; the note at the end of this file). No gate, reading or prediction
  changed. Next: one isolated candidate package (record §8.7), Arik's call.

**Label.** W4b-2t ("the contact transition"). It changes no registered physics and no registered algorithm. The one contact
variant here (M36 "area", §2.1) is a **diagnostic comparator, not a candidate**: it runs only inside this package's sweep and
at the five attempts' replays, never over a window. Whatever it reads, nothing here adopts it. No W4b-2q gate, reading or
prediction is re-read; W4b-2q's registered outcomes and its §10 supplement stand.

**Archive:** `~/parflow-runs/w4b2t/` (fresh). Read only: `~/parflow-runs/w4b2q/C2/` and `~/parflow-runs/w4b2c/K_fo/`
(checkpoints, `iterates.json`, native run files) and `~/parflow-runs/w4b2q/W4b2q_review.json`. Units: m³ unless stated;
1 L = 1e-3 m³, 1 mL = 1e-6 m³; rates in m³/d; pressures and heads in m; a scaled residual is a pressure or head over tol_p.

**Not in this package:**
- the correction itself, tested over a window against C2 (registered only if this package reads "supports a continuity
  correction", §4);
- the limited numerical gap at ×0.01 (record §10.7 step 3) and the construction hypothesis (step 4);
- anything about the resolved/represented path mismatch (§0, "what this cannot show").

## 0. What this package is

Five interface-loop attempts did not converge, and all five chatter across one rule in `Coupler.contacts()` (record §10.1):

| attempt | run, host tolerance | chunk k | checkpoint | limiting component |
|---|---|---|---|---|
| K62 | W4b-2c's K_fo, ×1 | 62 (attempt 0, full length; halved and accepted at attempt 1) | `w4b2c/K_fo/checkpoints/c0063.npz` | `far:13:0` |
| K68 | W4b-2c's K_fo, ×1 | 68 (attempt 0, full length; halved and accepted at attempt 1) | `w4b2c/K_fo/checkpoints/c0069.npz` | `far:15:0` |
| C64 | W4b-2q's C2, ×0.01 | 64 (attempt 0; accepted flagged) | `w4b2q/C2/checkpoints/c0065.npz` | `far:9:0` |
| C66 | W4b-2q's C2, ×0.01 | 66 (attempt 0; accepted flagged) | `w4b2q/C2/checkpoints/c0067.npz` | `far:14:0` |
| C71 | W4b-2q's C2, ×0.01 | 71 (attempt 0; accepted flagged) | `w4b2q/C2/checkpoints/c0072.npz` | `far:8:0` |

Three bounded steps, on these five attempts only:
1. **R: the registered replays.** Each attempt is replayed from its checkpoint, at its own host tolerance and chunk length,
   with the registered contact and an iteration budget of 24 (three times the registered 8). The first 8 iterates must
   reproduce the archived attempt exactly (gate I). The rest answers: does the registered loop converge with more
   iterations?
2. **S: the frozen-state sweep.** From each attempt's restored chunk-start state, the interface map is evaluated (W4b-2e
   M31's probe) with the limiting segment's trial volume swept across the threshold V_thr, every other input held at the
   attempt's last iterate. It archives the wet and dry areas, the active boundaries, the exchange and the sub-models'
   storage, under the registered rule, the comparator rule (M36 "area") and, locally, the rule without the override (the
   W4b-1c defect, to measure what the safeguard prevents).
3. **X: the comparator replays.** Each attempt is replayed as in R with one change: M36 "area" (§2.1), which keeps the
   override's storage guarantee and drops its area jump.

**The question:** is the non-convergence at these five attempts caused by the contact map's discontinuity at U = 0 — so
that removing the area jump, with the dry model's storage guarantee kept, lets the loop converge — or does it persist
without the jump?

**What this cannot show.** The rate jumps integrate to about 0.030–0.032 L per affected segment over one chunk (record
§10.1), and branch switches occur only on chunks 62–74 to t_b. The resolved/represented subsurface intake gap at t_a is
81.88 L (record §10.5). Nothing here can explain that gap, and nothing here is read as bearing on it.

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

**F1. The rule** (`network/pids_network/sidecar/coupler.py`).
- `contacts()` (lines 822–865). For a channel with V > 0, the physical wet fraction (line 846) is
  wet = min((2·min(d − h_ae,f, D) + w)/(2D + w), 1), with D = 0.3125 m, w = 0.25 m and h_ae,f = H_AE_SAND = −0.0689655 m.
- `layer_weights()`: the band is layers 43–46; its top is 0.25 m above the bed. Layer 47, the top cell (DZ 0.0625 m), is
  outside the band. U (the band's dry thickness) is 0 exactly when the fringe top is at or above the band top:
  d ≥ D − 0.0625 + h_ae,f = 0.181034 m.
- **The override (line 854, W4b-1c prereg §7 deviation 6):** U ≤ 0 → wet = 1. Just below the threshold the physical wet
  fraction tends to (2 × 0.25 + 0.25)/(2 × 0.3125 + 0.25) = 6/7. The jump is 1/7 of the perimeter.
- **The storage guarantee is a side effect of wet = 1.**
  - Line 956 gives the dry model a no-flow wall only when wet ≥ 1 − 1e-12, and a seepage wall otherwise.
  - Line 957 gives it a no-flow far boundary when far_dry is NaN, which is the case exactly when U = 0.
  - Without the override (deviation 6's defect), a dry model with U = 0 ran with a seepage wall and a no-flow far boundary
    and released its own stored water into the fill: −3e-3 m³/d on the FO chain at a 0.15 m table, decaying.
- **The record's `contact_dry` label** (line 1578) uses the same wet ≥ 1 − 1e-12 test.
- **Placement** (`_host_step`): Ew goes to the band layers by s_k, Ed by u_k (by thickness when U = 0 and Ed ≠ 0). Layer 47
  receives no exchange on any branch.
- **Sub-model storage is booked in no ledger.** The coupler's residual (line 1908) and the host's carry no sub-model term.
  Each sub-model has its own per-chunk ledger closure. dS_sub scales each model's storage change by the current wet or
  1 − wet (lines 946, 963). A change of wet between evaluations re-weights L·[wet·S_w + (1 − wet)·S_d] with no flux.

**F2. The FO segments' geometry** (`w4b2.v4_kw("loam", "dry", "rc_fo", "L1")`, `w4b_ladder.chain`).
- All 19 channels are identical: D 0.3125 m, w 0.25 m, L 0.2 m, n_f 0.31667, plan area 0.05 m².
- V = n_f · plan area · d. So:
  - V_max = 4.94797e-3;
  - **V_thr = n_f · A · (D − 0.0625 + h_ae,f) = 2.8664079e-3** (58 % of V_max), in closed form;
  - the physical wet fraction reaches 1 at V = 3.85600e-3 (78 %).
- The archived iterates agree with this: interpolating the archived u against V puts U = 0 at 2.866408e-3.

**F3. The five archived attempts** (`iterates.json`; `W4b2q_review.json`, `s1`).
- **All five:** t = 0.215264, 0.234360, 0.220472, 0.227416, 0.243040 d (K62, K68, C64, C66, C71); dt = 0.003472 d; 8 iterates;
  the feedback FEEDBACK_1D (tol_p 2e-4 m, ω0 0.5, Aitken, max_iter 8).
- **Final resid_max (it 7):** 2.949, 3.617, 1.309, 3.178, 1.809.
- **The limiting segment's switches across U = 0 from it 2:** 4, 3, 3, 4, 4.
- **The limiting segment's V_mid at it 7, against V_thr:** +0.0074, −0.598, +0.190, +0.071, +0.0057 mL.
- **At each switch,** the dry contact flips seepage ↔ noflow and E jumps by 8.5–9.6 L/d. The availability correction is
  inactive on the limiting segment.
- **The far residual's sign follows the branch.** From it 2, the limiting raw residual is positive on all 18 U = 0 iterates
  (0.262–1.405 mm) and negative on all 12 physical-branch iterates (0.285–1.359 mm).
- **K_fo's halved attempts (attempt 1, dt 0.001736) converged in 4 iterates** (0.063; 0.036). C1 converged at chunks 64, 66
  and 71 in 4 iterates.

**F4. The replay machinery exists and has passed identity before.**
- `run_coupled(start=, src_dir=, schedule=)` replays from an M18 checkpoint. c<row> holds the state at the start of chunk
  row − 1, and the host restores through `restore_from`.
- W4b-2e's gate I reproduced 72 of 72 native evaluations byte for byte from a checkpoint.
- W4b-2q's C1 reproduced K_fo bit for bit on a forced schedule.
- Each evaluation's native files are archived under `c<k>[r<n>]a<rung>` (K_fo's chunk 62: `c0062a0`, `c0062r1a0` …
  `c0062r11a0`, 8 at attempt 0 then 4 at attempt 1).

**F5. Costs.** About 2.4 s per coupled evaluation: C2 took 691 s for 289, K_fo 838 s for 379.

## 1. Stages and order

**B → R → S → X → summary.** Each stage runs in its own process, under `caffeinate -s -i` on AC power (`pmset -g batt`
checked first), in a fresh directory. An existing directory is moved aside, never overwritten. A JSON, once written, is not
rewritten.

| stage | what | evaluations (native / local) | cost (predicted) |
|---|---|---|---|
| B | M36, M37, the driver; tests first; the network and cases suites | — | ≈ 40 min (the suites) |
| R | the five attempts at 24, registered contact; gate I | ≤ 120 / 0 | ≈ 5 min |
| S | the probe at each attempt's chunk start: M0, the local and coupled sweeps | 40 / 160 | ≈ 5 min |
| X | the five attempts at 24, M36 "area" | ≤ 120 / 0 | ≈ 5 min |
| summary | the readings and the predictions | — | — |

**Stops.**
- B fails: nothing native.
- Gate I fails on an attempt: that attempt's S and X readings are "not readable (identity)". A deviation is logged, and the
  cause is found and R re-run before any of that attempt's readings is read.
- M0 fails on an attempt: its S readings are "not readable (probe identity)".
- X0 fails: X's readings are "not readable (construction)" on every attempt.

## 2. Constructions

### 2.1 M36 — the contact rule as a setting (`Coupler(contact_override=...)`)

`contact_override` ∈ {"registered", "area"}; "off" is accepted only by the probe (M37), never by a Coupler.

- **"registered"** (the default): bit-identical to the current code.
- **"area"**: at U ≤ 0 the dry model is closed and the wet fraction stays physical.
  - The dry model is closed: a no-flow wall and a no-flow far boundary, exactly as the override closes it now.
  - The wet fraction stays the physical one (line 846), in [6/7, 1), instead of being set to 1.
  - Everything else is unchanged: S ≤ 0 → wet = 0, the head contact, the far readings and the placement.
  - Where U > 0, "area" equals "registered" bit for bit.
- **"off"** (probe only): no rule at U ≤ 0. The wet fraction stays physical, and the dry model keeps a seepage wall with a
  no-flow far boundary. This is deviation 6's defect, evaluated only to measure the release the safeguard prevents.

**The implementation's one structural change.** The dry model's wall is no-flow when it is closed (U ≤ 0) or when
wet ≥ 1 − 1e-12. Under "registered" the two conditions coincide: U ≤ 0 implies wet = 1, and physical wet ≥ 1 − 1e-12 implies
U = 0. So the registered contact is unchanged. `contact_dry` is labelled from the wall actually applied.

**"area" separates the physical contact area from the dry model's activation,** as the review requires:
- **The layer-47 wall** (2 × 0.0625 m of the 2D + w perimeter, 1/7):
  - its wet portion (physical wet − 6/7, from 0 at V_thr to 1/7 at V = 3.856e-3) belongs to the wet contact, whose exchange
    is placed in the band layers by s_k (the registered placement);
  - its dry portion (1 − wet) has no contact.
  - `wet_share_L47` (W4b-2a) becomes continuous: 0 at V_thr, 1/7 at wet = 1.
- **The storage guarantee is kept exactly.** At U ≤ 0 the dry model is closed, as under the override: Ed = 0, its far
  exchange is 0, and its storage is conserved.
- **The only change from "registered"** is the wet contact's area when U ≤ 0.

**"area" is a diagnostic.** It is not the registered construction, and it is not proposed as one. The reasons:
- the layer-47 wall's flux spread over the band layers is the registered placement, not a validated one;
- the dry portion's no-contact is a choice;
- "area" runs over no window here.

### 2.2 M37 — the probe's rule and detail (`Coupler._probe`)

- **`evaluate(V_mid, Ψ, host=True, override=None)`.** `override` sets `contact_override` for that one evaluation; the
  coupler's own setting is restored after it, including after a failed evaluation. None means the coupler's own setting,
  bit-identical to W4b-2e's evaluate.
- **The probe record gains `detail`** (probe records only; loop records are unchanged). Per segment with a lumped contact:
  - the wet contact's kind and head;
  - wet, S, U, far_wet and far_dry;
  - the dry wall applied ("seepage" or "noflow") and the dry far ("dirichlet" or "noflow");
  - the wet and dry models' storage per unit axial length (S_w, S_d) at the chunk start and after the evaluation, and L;
  - the evaluation's Ew, Ed, F_wet and F_dry (proposals);
  - the override setting used.
- **`info` gains `U_of(k, V)`,** the band's dry thickness by `layer_weights` (a pure read), so the driver finds V_thr from the
  code's own rule.

### 2.3 The threshold, the trial points and the budgets (fixed here)

**V_thr per attempt.** For the limiting segment j, V_thr,j is found by bisection on `U_of(j, ·)` between V_max / 2
(U > 0) and V_max (U = 0), to an interval ≤ 1e-16 m³. V_thr,j is the upper end, the smallest sampled V with U = 0.
- **Check S0:** U(V_thr,j − 1e-10) > 0 and U(V_thr,j + 1e-10) = 0.
- Its difference from F2's closed form is reported. All 19 segments are identical, so V_thr is expected to be the same for
  every attempt.

**The reference input x_ref** is the archived attempt's iterate 7: its V_mid_in and Psi_in. The sweep replaces entry j of
V_mid only. Every other trial volume and every far pressure stays at x_ref.

**Offsets.** Δ = {1e-10, 1e-9, 1e-8, 1e-7, 1e-6, 1e-5} m³ (0.1 µL to 10 mL), with δ1 = 1e-10, δ2 = 1e-9 and δ3 = 1e-6. The
widest point stays within 0.35 % of V_thr, and the archived iterates from it 2 lie within ±5.5 mL of it (−5.43 to +5.31 mL).

**Per attempt:**

| evaluation | rule | points | native | local |
|---|---|---|---|---|
| M0 identity | registered | x_ref and the archived iterate 0's input, local and coupled | 2 | 2 |
| local sweep | registered | V_thr ± Δ | — | 12 |
| local sweep | area | V_thr ± Δ | — | 12 |
| local sweep | off | V_thr + Δ | — | 6 |
| coupled sweep | registered | V_thr ± δ1, V_thr ± δ3 | 4 | — |
| coupled sweep | area | V_thr ± δ1 | 2 | — |

That is 8 native and 32 local evaluations per attempt, 40 and 160 in all. Nothing else is evaluated, and no point is added
after a reading.

**R and X.**
- **The attempt:** the archived chunk start (the checkpoint), dt 0.003472 d (`schedule=[dt]`, t_end = t + dt), and the
  attempt's host tolerance factor (K: 1; C: 0.01).
- **The construction:** K's as W4b-2c ran it, copied from `w4b2q._c_run`. That is WL + M34 "capped", `wet_gain_diag`, the
  controlled rain schedule and its switches, archive_iterates and the incremental stream.
- **The feedback:** `c_feedback()` with max_iter 24 (on_limit "flag"; a forced chunk cannot be halved). Nothing else
  changes: tol_p, ω0 and the Aitken clamp stay as registered.
- **The budget:** 24 iterates is three times the registered limit. Up to the limit, a run with max_iter 24 computes exactly
  what a run with 8 computes: the limit only stops the loop. So R's iterates 0–7 are the archived attempt.
- **One chunk per run;** nothing past it.

### 2.4 The driver and B (tests first)

`parflow/cases/w4b2t.py`, with stages B, R, S, X and summary. It reuses:
- W4b-2q's construction (`_c_run`'s keywords, `c_feedback`);
- W4b-2n's `records_identical` / `R0_FIELDS` and `native_totals`;
- W4b-2e's `full_decks_equal`, `_native_equal` and its M0 field lists.

**Tests** (`network/tests/test_w4b2t.py`), written first:
1. **M36 "registered" is bit-identical:**
   - passing it equals not passing it, on the contacts and on a full iterate of a mock chain whose fringe crosses into
     the top cell;
   - `Coupler(contact_override="off")` raises.
2. **M36 "area" on the mock:**
   - at U = 0, wet equals the physical formula and lies in [6/7, 1);
   - the dry model's wall and far are no-flow; Ed = 0 and F_dry = 0 exactly; its storage is unchanged to 1e-12;
   - at U > 0, every contact field and advance equals "registered" bit for bit;
   - E is continuous across V_thr on the mock: the jump is ≤ |Ed| at the left limit, plus the one-sided variation.
3. **"off" in the probe only** reproduces deviation 6's release on the mock: Ed < 0 at U = 0, with a no-flow far.
4. **M37:**
   - `evaluate(override=…)` leaves the coupler's own setting in place, after success and after a failure;
   - override None reproduces W4b-2e's records;
   - `detail` is present on probe records and absent from loop records;
   - `U_of` agrees with `layer_weights`.
5. **V_thr:** the bisection meets S0, and on the FO geometry it equals the closed form to ≤ 1e-15 m³.
6. **Gate I's comparator** on synthetic archives:
   - `retained` is excluded, and omega_out is compared on iterates 0–6 only;
   - a one-bit change in any compared field, deck or press file fails it.
7. **The readings** (§3) on synthetic inputs, one case per label. That includes the combined and overall readings and the
   switch count.
8. **The existing suites pass unchanged,** including every feedback-loop, probe and WL test.

## 3. Gates and readings

### 3.1 R — the registered replays (`W4b2t_R_<attempt>.json`)

**Gate I passes on an attempt when all of these hold:**
1. **Records:** R's iterates 0–7 equal the archived attempt's iterates 0–7 on W4b-2n's R0_FIELDS, with two exceptions:
   - `retained` is excluded: the archived it 7 was retained on C2, and the replay continues;
   - `omega_out` is compared on iterates 0–6 only: the archived it 7 hit the limit, and the replay continues.
2. **Native:** for those 8 evaluations, the complete deck (`.out.pftcl`) and `press.00001` are byte-equal to the archive's
   same-named ones, and none is missing.
3. **Start:** the restored host clock equals the checkpoint's t, and the stream's header carries the checkpoint's path and
   SHA-256.

**Reading R1 (per attempt):**
- "converges at it i": the first iterate with resid_max ≤ 1, i ≤ 23;
- or "not converged in 24".

**Reported:**
- every iterate's resid_max, limiting component and ω;
- the limiting segment's branch at each iterate and its switches across U = 0 from it 2;
- the switches of every segment;
- the last iterate's V_mid,j − V_thr,j;
- the evaluations, native steps and Newton iterations.

### 3.2 S — the frozen-state sweep (`W4b2t_S.json`)

**Gate M0 (the probe's identity), per attempt.** The identity evaluations reproduce the archived iterates 0 and 7
bit for bit:
- **local:** inflow, V_mid_in, V_mid_out, E, Ew, Ed, F, the proposals, accepted, gap_m3, wet_frac and contact;
- **coupled:** those, plus Psi_in, Psi_out, resid_raw_m, resid_scaled, resid_max and capture_diag_m3.

The hook's Ψ0 must equal the archived iterate 0's Psi_in. Check S0 (§2.3) must hold.

**Notation.** E_j is segment j's proposal (pre-correction). Ψ_j is the limiting component far:j:0. f_j = V_mid_out,j − V_mid,j
is the fill map's step. "(±δ)" is the evaluation at V_thr,j ± δ under the named rule, registered unless marked.

**Reading S1, the contact jump (local, registered).**
- **The terms:**
  - J_E = |E_j(+δ1) − E_j(−δ1)|;
  - K_E = max(|E_j(+δ2) − E_j(+δ1)|, |E_j(−δ2) − E_j(−δ1)|).
- **"discontinuous at U = 0"**: J_E > 10·K_E and J_E ≥ 0.01·|E_j(−δ1)|.
- **"continuous at U = 0"**: J_E ≤ 10·K_E.
- **"not separable"**: otherwise.
- **Reported:**
  - at ±δ1: wet, S, U, the dry wall and far, Ew, Ed, F_wet, F_dry and `wet_share_L47`;
  - the ratio E_j(+δ1)/E_j(−δ1) against 1/wet(−δ1);
  - the split of J_E into its Ew and Ed parts.

**Reading S2, the fill step's direction (local, registered).** f_j at every sampled point.
- **"crossing"**: f_j(−δ1) > 0 and f_j(+δ1) < 0. At x_ref, the fill update pushes the trial across the threshold from both
  sides; there is no root of the fill map within ±δ1 of V_thr.
- **"branch root (side)"**: f_j changes sign between two consecutive sampled points on one side. At x_ref, the fill map has
  a root on that branch, between those points.
- Both labels may hold. "neither" otherwise.
- **Reported:** f_j in m³ and as the scaled head residual.
- **This is a statement about the fill component at x_ref,** not a fixed point of the coupled map, whose far components move
  too.

**Reading S3, the far response (coupled, registered).**
- **The terms:**
  - J_Ψ = |Ψ_out,j(+δ1) − Ψ_out,j(−δ1)|;
  - K_Ψ = max(|Ψ_out,j(+δ3) − Ψ_out,j(+δ1)|, |Ψ_out,j(−δ3) − Ψ_out,j(−δ1)|).
- **"far discontinuous"**: J_Ψ > tol_p and J_Ψ ≥ 10·K_Ψ. At one input, the limiting far response differs between the branches
  by more than the loop's tolerance.
- **"far continuous"**: J_Ψ ≤ tol_p.
- **"not separable"**: otherwise.
- **Reported:**
  - the same terms over every far component (the maximum and its name);
  - the full scaled residual at the 4 points and its fill / far split;
  - J_Ψ / tol_p.

**Reading S4, the area rule and the dry state (local and coupled).**
- **Gate X0 (the comparator's construction), on every attempt:**
  1. at every −δ point, the "area" local record and `detail` equal the registered ones bit for bit (U > 0);
  2. at every +δ point under "area": segment j's dry wall and far are no-flow, Ed_j = 0 and F_dry = 0 exactly, and
     L·(1 − wet)·|S_d,after − S_d,start| ≤ 1e-12 m³;
  3. at every +δ point under "area": wet_j equals the physical formula to 1e-15 and lies in [6/7, 1).
- **"area continuous"**: both
  - J_E^A = |E_j^A(+δ1) − E_j(−δ1)| ≤ 0.01·J_E, and
  - J_Ψ^A = |Ψ_out,j^A(+δ1) − Ψ_out,j(−δ1)| ≤ 0.1·tol_p.
- **"area not continuous"**: otherwise.
- **Reported, gating nothing:**
  - under "registered" at +δ: the dry model's wall and far, Ed, F_dry and its storage change. The guarantee's actual source
    (F1) is shown on the data;
  - under "off" at +δ: Ed_j, F_dry and L·(1 − wet)·(S_d,after − S_d,start). This is the per-chunk release the guarantee
    prevents;
  - the implied sub-model storage L·[wet·S_w + (1 − wet)·S_d] at the chunk start, weighted by the wet fraction at ±δ1,
    under "registered" and "area". The registered rule's jump is booked nowhere (F1).

### 3.3 X — the comparator replays (`W4b2t_X_<attempt>.json`)

**Reading X1 (per attempt):** "converges at it i" (i ≤ 23), or "not converged in 24".

**Reported:** as R1, plus at the last iterate:
- wet_j, V_mid,j − V_thr,j, and the branch (physical wet in (6/7, 1) is a state the registered rule never retains: record
  §10.1);
- the accepted E and its proposal;
- the dry models' closures, with Ed = 0 checked on every closed (U = 0) segment and iterate.

### 3.4 The combined reading, per attempt, and the overall reading

**Per attempt:**
- **"the transition"**: all of these hold.
  - I, M0, S0 and X0 pass;
  - S1 reads "discontinuous at U = 0";
  - S3 reads "far discontinuous";
  - S4 reads "area continuous";
  - R1 reads "not converged in 24", with the limiting segment switching across U = 0 at least twice in R's last 8 iterates;
  - X1 converges at it ≤ 7, within the registered budget.
- **"the transition (slow)"**: as "the transition", except that R1 converges at some it in 8–23. A state meeting the
  tolerance exists on the registered rule, and the jump delays reaching it.
- **"partly the transition"**: as either of the above, except that X1 converges at some it in 8–23.
- **"not the transition"**: any of these:
  - X1 reads "not converged in 24";
  - S1 is not "discontinuous at U = 0";
  - S3 is not "far discontinuous";
  - S4 reads "area not continuous".
- **"not readable (identity | probe identity | construction)"**: I, M0 / S0 or X0 fails.

**Overall:**
- **"supports a continuity correction"**: every attempt reads "the transition" or "the transition (slow)".
- **"cause unresolved"**: any attempt reads "not the transition".
- **"partial"**: otherwise. It is reported per attempt, and no attempt's reading is generalised to another.

### 3.5 Predictions (registered; separate from the readings)

- **P1.** Gate I passes on all five (confidence high).
- **P2.** M0 and S0 pass on all five (high).
- **P3.** S1 reads "discontinuous at U = 0" on all five, with E_j(+δ1)/E_j(−δ1) − 1 in [0.165, 0.170], the area ratio
  1/6 (high).
- **P4.** S2 reads "crossing" on all five (moderate–high).
- **P5.** S3 reads "far discontinuous" on all five, with J_Ψ ≥ 2·tol_p (moderate).
- **P6.** X0 passes, and S4 reads "area continuous" on all five (moderate–high).
- **P7.** R1 reads "not converged in 24" on all five (low): F3's alternation is expected to persist, although a long enough
  run of iterates on one branch could settle the far residual.
- **P8.** X1 converges at it ≤ 7 on all five (moderate).
- **P9.** The combined reading is "the transition" on all five, and the overall reading is "supports a continuity correction"
  (low–moderate; it needs P7 and P8).

A miss stays a miss.

## 4. What comes out, and the decisions it feeds (each Arik's call)

**"Supports a continuity correction."**
- The override's area jump is the evidenced cause of the five non-convergences.
- The guarantee comes from closing the dry model, not from setting wet = 1.
- **The next registration** would test a correction alone against C2, over the window to t_b, with identical host
  tolerance (×0.01), schedule (K_fo's), feedback and construction. Its starting point would be M36 "area", renamed as a
  candidate. It would need:
  - continuity of the area / flux law at U = 0 on the run's own transitions;
  - the storage guarantee over the run: every closed dry model has Ed = 0 and conserves its storage;
  - the layer-47 area's ownership stated and `wet_share_L47` continuous;
  - the books (coupler and host residuals, M28's C_sub);
  - C2's 3 flags against the candidate's;
  - the registered observables against C2's as a sensitivity, not a validation.
- No storage, capture or outlet law would change with it.
- Then record §10.7 step 3 (the numerical gap) would run at whichever construction is chosen.

**"Cause unresolved".**
- The jump is not sufficient to explain the non-convergence; what the readings show is reported, and the cause is not
  inferred beyond them.
- The far contraction or the host's response at ×0.01 then stays the open question.
- Step 3 proceeds on the registered rule, with the flagged chunks bounded by continuation, as record §10.7 already requires.

**"Partial".** Per attempt. In particular, a split between K_fo (×1) and C2 (×0.01) is reported as such, and neither run's
reading is generalised to the other.

**What the readings will not establish:**
- that "area" is physically right: the dry layer-47 portion's no-contact and the band placement of the wet portion's
  exchange are choices, not validated laws;
- any trajectory effect: no window is run with "area";
- convergence at any chunk other than these five, or at C1's converged chunks where segments switched too;
- anything about the 81.88 L subsurface intake gap, the onsets, the depletions or the exit (§0);
- that a fixed point of the coupled map does or does not exist off the sampled ray.

## 5. Costs, wall caps, conduct

**Wall caps** (soft: checked at chunk ends):
- R and X: 15 min per attempt. A single chunk cannot be cut short, so an overrun is reported as "cost-limited" after it
  returns.
- S: 30 min, checked after each attempt's probe returns.

**Total predicted:** ≈ 15 min of runs, plus B's suites.

**Conduct.**
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Long stages run under `caffeinate -s -i` on AC power.
- Nothing is pushed.

**The record:** `validation/sanity/W4b-2t_contact_transition__<date>.md`.

## 6. Not done here

- No window run with "area", and no candidate. A correction is registered only after this package reads.
- No change to the registered contact, its default, the host tolerance, the chunk rule, the relaxation or the iteration
  limit of any registered run.
- No storage, capture, outlet or placement law.
- No R4 work, no tolerance study (step 3), no construction hypothesis (step 4), no ladder, no W5.
- No re-reading of W4b-2q, W4b-2c or W4b-2e.

## 7. Deviations

**Deviation 1 (2026-10-16, at B, before any native run or reading): the combined reading's coverage, and the switch count.**
§3.4 leaves two cases without a label, and §3.1 does not define its counts exactly. The reader (`w4b2t.combined_reading`,
`switch_counts`) is fixed here, before anything is read:
- **(a) R stalls without switching.** Every condition of "the transition" holds except the switching clause: R1 reads "not
  converged in 24", but the limiting segment switches across U = 0 fewer than twice in R's last 8 iterates. The attempt reads
  **"unlabelled (R stalled without switching)"**, whatever X1 reads. It is neither "the transition" nor "not the
  transition", so the overall reading is "partial".
- **(b) A run fails.** An R or X run that raises, aborts, or ends with fewer than 24 iterates without converging gives R1 or
  X1 **"not readable (run)"**. The attempt then reads "not readable (run)", unless an earlier step below decides it.
- **The order of the steps:**
  1. I → "not readable (identity)";
  2. M0 or S0 → "not readable (probe identity)";
  3. X0 → "not readable (construction)";
  4. S1, S3 or S4 → "not the transition";
  5. X1 "not converged in 24" → "not the transition";
  6. R1 or X1 "not readable (run)";
  7. then the labels of §3.4 and (a).
- **The counts.**
  - A switch across U = 0 is a pair of consecutive iterates whose limiting-segment branch (the W4b-2q review's
    `wet_branch`: "U = 0" | "S = 0" | "physical") changes into or out of "U = 0". A change between "S = 0" and "physical" is
    not one.
  - "From it 2" counts the pairs (i, i + 1) with i ≥ 2, as record §10.1 counted them.
  - "R's last 8 iterates" are iterates 16–23, which make 7 pairs.

**Deviation 2 (2026-10-16, at B, before any native run or reading): X0's first clause and S4's far term, restricted to
segment j. My registration error.**
- **The defect.** M36 is a coupler-wide setting, so in S "area" changes every segment at U = 0, not segment j alone. At
  x_ref (the archived iterate 7) segment j is not the only one at U = 0. The others are, read from `iterates.json` (`u_sum`)
  as inputs, not readings:
  - K62: segments 10–13;
  - K68: 7–14;
  - C64: 9–12;
  - C66: 9–14;
  - C71: 8–13.

  So, as registered:
  - X0 clause 1 (the whole "area" record at −δ equals the registered one) fails by construction, and X would read "not
    readable (construction)" on every attempt for a reason that is no defect of M36;
  - S4's J_Ψ^A = |Ψ^A(+δ1) − Ψ(−δ1)| mixes the other segments' rule change, at fixed V_j, into the continuity across V_thr,j.

  The mock test caught it (`test_M36_area_E_is_continuous_across_V_thr_where_registered_jumps`: every mock segment sits at
  U = 0).
- **The restatement:**
  - **X0 clause 1:** at every −δ point, segment j's own quantities under "area" equal the registered ones bit for bit:
    - its `detail` entry (the rule label apart);
    - E_proposal, Ew_proposal, Ed_proposal and F_proposal;
    - wet_frac, contact, contact_dry, s_sum and u_sum.

    A segment's proposal depends only on its own trial volume and far pressures. The network-coupled fields (V_mid_out,
    the accepted E, the residual) differ by design.
  - **S4:**
    - J_E^A = |E_j^A(+δ1) − E_j^A(−δ1)|. It equals the registered form when the restated clause 1 holds, since then
      E_j^A(−δ1) = E_j(−δ1).
    - J_Ψ^A = |Ψ_j^A(+δ1) − Ψ_j^A(−δ1)|, the "area" map across V_thr,j, from the coupled "area" ±δ1 evaluations that §2.3
      already registers.
    - The thresholds (0.01·J_E, 0.1·tol_p) are unchanged.
  - **Reported, gating nothing:**
    - the registered form |Ψ_j^A(+δ1) − Ψ_j(−δ1)|;
    - Ψ_j^A(−δ1) − Ψ_j(−δ1), the effect of the other segments' rule at fixed V_j;
    - the number of other segments at U = 0 at x_ref.
- **Unchanged:** X0 clauses 2 and 3 (segment j at +δ), S1–S3, the evaluations and their order, and X itself. X's replays
  apply "area" to every segment, as M36 is registered.

**Erratum to deviation 2's list (2026-10-16, after S; no rule changed).** The list above gives each attempt's **full** U = 0
set at x_ref, which includes segment j where j itself is at U = 0. The other segments at U = 0 (`W4b2t_S.json`,
`X0.other_U0_at_x_ref`) are:

| attempt | other segments at U = 0 |
|---|---|
| K62 | 10–12 |
| K68 | 7–14 |
| C64 | 10–12 |
| C66 | 9–13 |
| C71 | 9–13 |

**Review integration (2026-10-16, after landing).** Codex's review
(`validation/sanity/W4b-2t_critical_review__2026-10-16.md`, untracked) is integrated in the record's §8.
- **No gate, reading or prediction changed.** `W4b2t_review.json` recomputes the summary from the stage JSONs. The overall
  reading, the five combined labels and the nine predictions equal `W4b2t_gates.json`.

Notes against this prereg:
- **Deviation 2 is accepted** as a correction to the measurement definition. The result reads "as amended before native
  runs" (record §8.2).
- **§3.3's S4 tested continuity at inactive dry walls only.** Every dry exchange in R, S, X, K_fo and C2 is exactly 0
  (record §8.1). Where a dry wall carries exchange, M36 "area" switches Ed off at U = 0, and the total E jumps. The mock
  shows 3.72e-4 m³/d.
- **§3.4's "the transition (slow)" is for R at it 8–23.** The reader `w4b2t.combined_reading` did not enforce the range.
  `combined_reading_v2` does (record §8.5). The landing is unchanged: its only converged R is C64, at it 10.
- **The mock test named in deviation 2** is renamed `test_M36_area_Ew_is_continuous_and_the_dry_closure_switches_Ed`
  (record §8.1).
- **"Physical wet fraction"** in this prereg means the existing geometric formula. The wet exchange is placed in band
  layers 43–46 (record §8.4).
