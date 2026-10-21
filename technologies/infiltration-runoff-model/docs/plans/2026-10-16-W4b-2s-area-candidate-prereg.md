# W4b-2s pre-registration — the area candidate: mock closure and reopening checks, then one paired window sensitivity against C2

**Date:** 2026-10-16, registered before any build or run.

**Parent:** the W4b-2t record (`validation/sanity/W4b-2t_contact_transition__2026-10-16.md` §8.7) and Codex's W4b-2t review
(`validation/sanity/W4b-2t_critical_review__2026-10-16.md`, untracked). This package is the review's practical sequence,
steps 1–4 (record §8.7 items 1–4):
1. one isolated candidate package: the wet-area weighting and the dry closure named apart, the active dry-wall switch
   stated, and local closure and reopening checks on the mock before any native window;
2. one paired window from the window start to t_b against the archived C2;
3. operational and accounting acceptance, registered apart from physical improvement;
4. the full sensitivity, with no favourable endpoint chosen.

Step 5 (the numerical qualification gap) is not in this package.

**Approved by Arik 2026-10-16:** "proceed to register the candidate package", on the reply that described it as:
- name the area weighting and the dry closure as two separate parts, and state the remaining dry-exchange jump;
- test closing and reopening on the test setup with seeping dry walls, before any ParFlow run;
- then run one full storm window against C2, with the same host tolerance (×0.01) and K_fo's chunk schedule.

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated.
- **Landed 2026-10-17** (`validation/sanity/W4b-2s_area_candidate__2026-10-17.md`). L reads "proceed": the contract holds,
  the mock does not resolve a stall, and L5 passes. W reaches t_b with no flag (C2: 64, 66, 71), and W-C and W-I1 pass. The
  acceptance reads "accepted". P1–P15 all hit. No dry wall was active on W, so the stated switch is untested on native states.
- **Codex review integrated 2026-10-18** (record §11). The result and every gate stand. The switch's wall part (Ed) was 0
  throughout W. Its far part (F_dry) acted on the open side of all 30 closures and 30 reopenings (§2.1 (d) note).

**Label.** W4b-2s ("the area candidate").
- The candidate is M36 "area" (`Coupler(contact_override="area")`, a88dd4d), unchanged. In W4b-2t it was a diagnostic
  comparator. Here it is a candidate, tested over a window.
- This package adds no coupler or host code. Its one new construction is a read-only ledger over a run's archive (M38,
  §2.2).
- It changes no registered default. The registered contact stays the default of every registered run, whatever this
  package reads, until Arik adopts a construction (§4).
- No W4b-2t, W4b-2q or W4b-2c gate, reading or prediction is re-read.

**Archive:** `~/parflow-runs/w4b2s/` (fresh). Read only:
- `~/parflow-runs/w4b2q/`: `C2/` (checkpoints, `iterates.json`, `coupled.npz`, native files), `W4b2q_C2.json`,
  `W4b2q_E.json`, `W4b2q_M.json`, `M_C2_meter.npz`;
- `~/parflow-runs/w4b2t/W4b2t_review.json`.

Units: m³ unless stated; 1 L = 1e-3 m³, 1 mL = 1e-6 m³; rates in m³/d; pressures and heads in m; times in d. τ is W4b-2q's
comparison tolerance from R4's value (W4b-2q prereg §4.1).

**Not in this package:**
- the numerical qualification gap (W4b-2t record §8.7 step 5; W4b-2q record §10.7 step 3);
- a change of the band placement, the layer-47 ownership or the dry activation, or of any storage, capture or outlet law;
- a segment-only intervention (W4b-2t record §8.2);
- any claim about physical improvement, the 81.88 L subsurface intake gap, the onsets or the depletions against R4.

## 0. What this package is

Two questions, in order:
1. **L (the mock, before any native run).** Does the candidate do what its contract says (§2.1) at active dry walls,
   through a closure and a reopening, approaching the threshold from both sides? The contract:
   - the wet area is continuous across the threshold;
   - a closed dry model exchanges nothing and keeps its water;
   - the only jump in the exchange is the stated dry-exchange switch;
   - the new storage ledger is exact.

   If the contract fails, or the stated switch stalls the mock loop, no native window runs. The rule is then resolved by a
   new registration (§4).
2. **W (native).** The candidate runs C2's whole trajectory, t = 0 to t_b, with everything else identical.
   - Is the run operationally and accounting-wise acceptable (§3.4)?
   - How much do the registered observables change (§3.5)? This answer is a sensitivity, not a validation. The contact law
     changes on purpose, so the candidate's observables need not equal C2's.

**What this cannot show.**
- That "area" is physically right. The wet portion of the layer-47 side faces puts its exchange in the band, and the dry
  portion has no contact at U = 0. Both are choices (§2.1).
- The dry-exchange switch's effect on native states, if no dry wall is active on the window. Every dry exchange archived on
  K_fo and C2 is exactly 0 (F3).
- Anything about other windows, soils or initial states, where dry walls can be active.
- The numerical error of either run (step 5).
- Better physics from a changed path allocation or a closer volume (review step 4).

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

**F1. The candidate** (`network/pids_network/sidecar/coupler.py` at 8f40ee1).
- `contacts()`: the wet fraction is the geometric formula, min((2·min(d − h_ae,f, D) + w)/(2D + w), 1) (line 855). Under
  "registered", U ≤ 0 sets wet = 1 (lines 863–865). Under "area" it stays the formula.
- `_dry_closed()` (line 877): the dry model is closed where U ≤ 0.
- `_dry_walls()` (line 882): the dry wall is no-flow where the model is closed or wet ≥ 1 − 1e-12, and seepage at h_ae,f
  otherwise. The dry far is no-flow where far_dry is NaN, which is where U = 0.
- `_advance_submodels()`:
  - Ed = ΔI_wall · A_wall · L · (1 − wet)/dt (line 982), and F_dry with the same weight;
  - `dS_sub` weights each model's storage change by the current wet or 1 − wet, at both ends (lines 967, 984).
- `_host_step()`: Ew goes to the band layers by s_k (line 1496), Ed by u_k (line 1498). Layer 47 receives no exchange.
- Where U > 0, "area" equals "registered" bit for bit: W4b-2t test 2 on the mock, and W4b-2t's X0 clause 1 natively on all
  five attempts.

**F2. The FO geometry** (W4b-2t prereg F2).
- V_thr = 2.8664079e-3 m³. Between V_thr and 3.85600e-3 m³, the wet fraction under "area" runs from 6/7 to 1.
- As U → 0+, the dry weight 1 − wet → 1/7. That is the dry portion of the two layer-47 side faces.
- The dry model's host coupling does not follow that area. far_dry samples the band's dry thickness U, which → 0, and Ed is
  placed over the band by u_k.
- `wet_share_L47` (`w4b2a.py:848`) is 0 at wet = 6/7 and continuous in wet.

**F3. Dry-wall activity in the archive** (`W4b2t_review.json`, `dry_wall_activity`). Ed and Ed_proposal are exactly 0 on
every segment-iterate of:
- K_fo (7,201 segment-iterates, to 0.457 d);
- C2 (5,491, to t_b);
- the W4b-2t replays and probes.

**F4. C2** (`W4b2q_C2.json`, `C2/iterates.json`, `C2/coupled.npz`, `W4b2q_E.json`).
- **The run:** 80 chunks on K_fo's schedule, 289 evaluations, 691 s. Chunks 64, 66 and 71 are flagged, at the U = 0
  threshold (W4b-2q record §10.1). The other chunks converge in 3 or 4 iterates.
- **The first record with a segment at U ≤ 0** (and V > 0) is chunk 62, attempt 0, iterate 1. Before it, "area" and
  "registered" compute the same thing.
- **The U = 0 period:**
  - 99 retained segment-chunks at U = 0, on chunks 62–73;
  - the rain stops at t_a, which is boundary 73;
  - the largest boundary volume above V_thr is 304.3 mL (boundary 69, segment 10), and the largest retained trial volume
    is 250.8 mL above it;
  - the mean retained E on U = 0 segments is 65.4 L/d.
- **The availability correction** changed the proposal on 327 retained segment-chunks (chunks 14–32 and 79), 41.20 L in all.
  Every retained transfer_gap is ≤ 3e-17 m³.
- **The books, at every endpoint:**
  - the network books' residual ≤ 2.5e-14 m³;
  - the metered identity ≤ 2.1e-17 m³;
  - c_R ≤ 0.2 mL;
  - the host domain residual −0.025 to −0.079 L;
  - M28: E = 1.8e-12 m³ against its bound 1.0e-6 m³; the parts' consistency 1.6e-18 m³.
- **The allocated layer-47 contact out** ((ii), `contact_alloc`) is 2.568 L at t_a and 2.883 L at t_b. Its share is 0 or 1/7.
- **At t_a:** the allocated contact out ((ii) + (iii) contact terms) is 138.01 L; the downstream exit ((iv) out) is 93.83 L;
  the subsurface intake ((ii) + (iii) gross in) is 0.08 L (0.10 L at t_b).
- Every other value at the endpoints is in `W4b2q_E.json`.

**F5. The storage state is already archived.**
- Each checkpoint `c<k+1>.npz` holds the state at the start of chunk k: every wet and dry sub-model's ψ profile (96 cells),
  I_wall, I_far and clock.
- `coupled.npz` holds, per chunk, the accepted wet fraction, S and U (`seg_wet_frac`, `seg_s_sum`, `seg_u_sum`), the far
  pressures (`seg_psi_far`, `seg_psi_far_dry`), `seg_dS_sub`, and the per-part changes `part_dS`, `part_Q`, `part_F` (the wet
  and dry models of each segment).
- So the review's storage diagnostics can be computed from a run's own archive, read only (M38).
- The end state at t_b is not checkpointed. The direct inventory check therefore covers chunks 0–78 (§2.2).

**F6. The current code reproduces C2.** W4b-2t's gate I reproduced C2's chunks 64, 66 and 71 byte for byte from their
checkpoints, at a88dd4d. Nothing in the coupler, host or ladder has changed since.

**F7. Costs:** C2 691 s; M on C2 32 s; W4b-2t's B 2,378 s.

## 1. Stages and order

**B → L → W → F (only if W flags a chunk) → M → E → summary.**
- Each stage runs in its own process, under `caffeinate -s -i` on AC power (`pmset -g batt` checked first), in a fresh
  directory.
- An existing directory is moved aside, never overwritten. A JSON, once written, is not rewritten.

| stage | what | native runs | cost (predicted) |
|---|---|---|---|
| B | M38, the readers, the driver; tests first; the network and cases suites | — | ≈ 40 min (the suites) |
| L | the mock checks (§2.4), and M38 on C2's archive | 0 | ≤ 10 min |
| W | the candidate on C2's trajectory to t_b (§2.3) | ≈ 290 | ≈ 12 min |
| F | the flags' bounded diagnostic (§2.5), only if W flags a chunk | ≤ 80 − k_f chunks | ≤ 15 min |
| M | H1's meter on W's accepted chunks (§2.6) | 80 replays | ≈ 1 min |
| E | the readings (§3.4–§3.5) | — | ≈ 1 min |
| summary | the predictions (§3.6) | — | — |

**Stops.**
- **B fails:** nothing runs.
- **L0 fails** (the scenario did not exercise what it must, §3.1): L stops before its other readings. The scenario is fixed
  by a §7 deviation, and L is rerun in a fresh directory. L0 reads nothing about the rule.
- **L5 fails** (the ledger on C2's archive): L reads "not readable (ledger)". M38 is fixed by a §7 deviation, and L5 is
  rerun, before W.
- **L reads "stop"** (§3.1): no native stage runs. The rule is resolved by a new registration (§4).
- **W-C fails:** W does not run. W-C is checked on the constructed arguments before the run.
- **W-I1 fails:** W's readings are "not readable (identity)", and F, M and E are not read. The cause is found and logged as a
  deviation.
- **M-I1 or M-I2 fails:** the metered readings are not read, and the acceptance reads "incomplete (meters)".

## 2. Constructions

### 2.1 The candidate and its contract

The candidate is M36 "area", unchanged. Its parts are named apart:

**(a) The wet-area weighting.** wet = the geometric formula (F1) at every V > 0, with no override at U ≤ 0. It is
continuous in V across V_thr. W4b-2t called it the "physical wet fraction". This package calls it the **geometric wet
fraction** (W4b-2t record §8.4).

**(b) The dry closure.** Where U ≤ 0, the dry model has a no-flow wall and a no-flow far boundary.
- Ed = 0 and F_dry = 0, and its storage is conserved.
- It redistributes its water internally while closed, so a reopening has memory (W4b-2t record §8.3).

**(c) The dry activation.** Where U > 0, the dry model has:
- a seepage wall at h_ae,f;
- a Dirichlet far boundary at far_dry, the pressure of the band's dry part (weighted by u_k);
- the weight L·(1 − wet).

**(d) The stated switch.** At V_thr, (c) changes to (b).
- Ed changes from Ed(U → 0+) to 0, and F_dry from F_dry(U → 0+) to 0.
- The switch is exactly 0 where the dry wall is inactive, that is, where the wall soil is drier than h_ae,f.
  - *Review note 2026-10-18 (no rule changed):* this holds for Ed only. F_dry switches at an inactive wall too: −0.0345 to
    −0.0084 m³/d on the open side of every native closure and reopening of W, and 2.93e-3 m³/d on the inactive mock (record
    §3.2, §11.1). F_dry advances the dry model only, and no host cell receives it. P7 and A10 registered Ed, and stand.
- Where the wall is active, the total exchange jumps by |Ed(U → 0+)|. The W4b-2t mock shows 3.72e-4 m³/d (W4b-2t record
  §8.1).
- **So the candidate's contact law is not continuous,** and this package does not call it continuous.
- **Why the switch exists.** On FO, the dry part's area tends to the dry portion of the layer-47 side faces (1/7 of the
  perimeter). Its host coupling tends to a band sliver whose thickness U tends to 0 (F2). The two disagree.
- **Why it is kept here.**
  - Closing the dry model is the storage guarantee (W4b-1c deviation 6).
  - Removing the closure to smooth the curve releases stored water: that is W4b-2t's "off".
  - The review excludes a smoothing width fitted to convergence.
  - A dry-activation rule that owns the layer-47 sides is a separate construction choice. It is not registered here.
  - The switch is measured instead (L1, A10).

**(e) The ownership of the layer-47 side faces** (W4b-2t record §8.1):
- **The wet portion** (geometric wet − 6/7: 0 at V_thr, 1/7 at wet = 1) belongs to the wet contact. Its exchange is placed in
  the band by s_k.
- **The dry portion** belongs to the dry model while U > 0, with its exchange placed in the band by u_k. Where U = 0 it has
  no contact.
- **Layer 47 itself** receives no exchange on any branch. `wet_share_L47` is an allocation for the partition (§3.5), not a
  placement.

**(f) The placement** is unchanged for this sensitivity: Ew by s_k and Ed by u_k, over band layers 43–46. It is a separate
construction hypothesis afterwards (review §4).

**(g) The unbooked sub-model state.**
- The inventory I = L·[w·S_w + (1 − w)·S_d] is booked in no ledger.
- Its re-weighting R_k (§2.2) is reported. It is never added to the host or the network balance, because adding it could
  count host soil storage twice (review §3).

### 2.2 M38 — the accepted-state contact ledger (read only)

**Inputs:**
- a run's checkpoints, `coupled.npz` and `iterates.json` (every record);
- a construction of the run's own coupler (`w4b_ladder.coupler_for`'s chain and sub-model settings) on a mock host. It is
  used only to restore sub-model states and read `.storage`, and to evaluate `layer_weights`, which is pure.

No coupler code changes, and no solver runs.

**Per chunk k (0 to n − 1) and lumped segment j, at the accepted (retained) state:**
- **The weights:** w_k (`seg_wet_frac`), S and U (`seg_s_sum`, `seg_u_sum`). The segment is **closed** when U ≤ 0 and the
  retained V_mid_in > 0.
- **The boundaries applied:** the dry wall (the retained record's `contact_dry`); the dry far, Dirichlet where U > 0 and
  no-flow otherwise.
- **The areas** (m²; P = 2D + w, length L):
  - wet: w·P·L, of which wet_share_L47(w)·w·P·L is on the layer-47 sides;
  - dry active: (1 − w)·P·L where U > 0;
  - inactive: (1 − w)·P·L where closed.
- **The pressure sampling:** far_wet (`seg_psi_far`), over the band's wet part by s_k; far_dry (`seg_psi_far_dry`), over its
  dry part by u_k.
- **The receiving layers:** `layer_weights` at the retained V_mid_in gives Ew·s_k/S and Ed·u_k/U per band layer. Layer 47
  receives 0.
- **The storages:** S_w and S_d per unit axial length at the start of chunk k, from checkpoint `c<k+1>`. The end of chunk k
  is the start of chunk k + 1, available to chunk 78.
- **The inventory:** I_k = L·[w_k·S_w(end of k) + (1 − w_k)·S_d(end of k)].
- **The weighted advance:** A_k = part_dS(wet) + part_dS(dry), which equals `seg_dS_sub`.
- **The re-weighting:** R_k = L·(w_k − w_(k−1))·(S_w(start of k) − S_d(start of k)), with w_(−1) = w_0.
- **The identity** I_k − I_(k−1) = A_k + R_k holds by algebra when the inputs agree. So it checks the ledger's inputs: the
  storages restored from the checkpoints against the booked part changes. It covers chunks 0–78 (F5).

**Transitions:**
- **A closure at chunk k:** the segment is open at k − 1 and closed at k. **A reopening:** closed at k − 1, open at k.
- **Per transition:**
  - the segment, the chunk and the time;
  - the open side's accepted Ed and F_dry: chunk k − 1 for a closure, chunk k for a reopening;
  - the closed duration, in chunks and days;
  - the dry ψ profile at closure (the start of the first closed chunk) and at reopening (the start of the first open
    chunk), and their max |Δψ|;
  - the dry storage at both ends.
- **Iterate crossings:** every pair of consecutive iterates in one attempt whose segment changes into or out of "U = 0"
  (W4b-2q's `wet_branch`), with Ed on the open side.
- **Activity:** W4b-2t's `dry_wall_activity` over every record.

### 2.3 W — the window

**The construction:** exactly `w4b2q._c_run("C2")`, with one change, contact_override = "area".
- K's construction: WL + M34 "capped", `wet_gain_diag`, the controlled rain schedule and its switches;
- t = 0 to t_b, with K_fo's chunk lengths forced (`k_schedule`);
- `c_feedback()`: max_iter 8, tol_p 2e-4, Aitken, ω0 0.5, on_limit "flag";
- host_tol_factor 0.01;
- `archive_iterates`, the incremental stream, checkpoints, stop_flagged 3, the wall cap 120 min.

**Gate W-C (the construction).** W's run record equals `W4b2q_C2.json` on every field that does not name the package:
feedback, schedule, rain_schedule, extra_switches, t_end, host_tol_factor, cap_min, stop_flagged, correction_wall, window,
and the `coupled` header apart from contact_override. W-C is checked on the arguments before the run and on the record
after it.

**Gate W-I1 (the identity before the threshold).** All of these hold, with exact equality and no tolerance:
1. every W record before C2's first U ≤ 0 record (chunk 62, attempt 0, iterate 1; F4) equals C2's on W4b-2n's R0_FIELDS,
   `retained` included;
2. the `coupled.npz` series rows 0–62 are equal (rows 0–62 are t = 0 and the ends of chunks 0–61);
3. checkpoints `c0001`–`c0063` are equal in content (the starts of chunks 0–62);
4. every native deck (`.out.pftcl`) and `press.00001` of chunks 0–61, and of chunk 62's first evaluation (`c0062a0`), is
   byte-equal to C2's.

### 2.4 L — the mock checks (no native run)

**The mock** is W4b-2t's (`test_w4b2t._mk`): the pad chain, loam, the responding host, WL + "capped" + `wet_gain_diag`,
`archive_iterates`. Its changes for L:
- the feedback is FEEDBACK_1D with on_limit "flag", W's form;
- the chunks are T.DT long;
- each segment gets a supply q(t), as in the W4b-2e mock's `supply`;
- the checkpoints are kept in memory (`on_chunk_start`).

**Two preps of the dry models:**
- **active:** every dry model's ψ starts uniform at −0.02 m, wetter than h_ae,f = −0.069 m everywhere, so that its wall seeps
  where it is open. L0 checks that it still seeps on the open side of each transition;
- **inactive:** the default, with no prep.

**The sequences.** Four runs: {"area", "registered"} × {active, inactive}. Each run:
- starts at V0 = 0.75 V_max, where U > 0 (the mock's V_thr is 0.798 V_max);
- supplies q to every segment for n_on chunks, then 0 for n_off chunks.

q, n_on and n_off are set at B from the retained `u_sum` of the "registered"/inactive run alone. They are set so that every
segment closes, stays closed ≥ 3 chunks, reopens, and stays open ≥ 3 chunks. Nothing else of that run is looked at. The
values are logged in §7 and committed before L runs.

**The sweep (L1).** W4b-2t's `sweep` construction: chunk 0 of the drain-down from 0.8 V_max, with segment 0 swept to
V_thr ± Δ, Δ = {1e-10, 1e-9, 1e-8} m³.
- Rules: "area" and "registered".
- Points: local at every point; coupled (host=True) at ±1e-10.
- Preps: active, inactive, and W4b-2t's `_wet_dry` (which reproduces the review's counterexample).

**L5: M38 on C2's archive** (read only). It checks the ledger on the registered native run before the candidate runs, and
it gives E C2's ledger for the pairing (§3.4 A9).

### 2.5 F — the flags' bounded diagnostic (only if W flags a chunk)

**Per flagged chunk (no run).** Its attempt's iterates are classified by the limiting segment's branch (`wet_branch`), its
switches across U = 0 from it 2, its dry wall, and Ed on the open side:
- "at the stated switch": ≥ 2 switches, with an active dry wall (Ed ≠ 0 on the open side);
- "at U = 0, inactive dry wall": ≥ 2 switches, with Ed = 0;
- "elsewhere": otherwise.

**The continuation (one run).**
- From W's checkpoint at the first flagged chunk k_f, the remaining schedule to t_b, with max_iter 24 (on_limit "flag").
  Everything else is W's.
- The budget only stops the loop, so the continuation is the trajectory with the flags given three times the iterations.
- **Its readings:**
  - "flags resolved": every chunk of the continuation converges within 24; otherwise "flags not resolved";
  - the effect: |continuation − W| at every endpoint after k_f, on V_F per row and in total, the network outlet volume, and
    the total exchange volume. τ is W4b-2q's: V_F's for V_F, (iv) out's for the outlet, (iii) out's for the exchange;
  - "bounded": every compared item ≤ τ/3; otherwise "material".

### 2.6 M — the meter

`w4b2q._replay_arm` (H1's construction: `replay_db` with tol_mult 1 and step_div 1) on W's 80 accepted chunks. Gates M-I1 and
M-I2 are W4b-2q's H-I1 and H-I2 (W4b-2q prereg §5.2) on W's archive:
- **M-I1, per chunk:** the replay's final state equals W's archived end state (max |Δp| ≤ 1e-12 m); Σ overlandsum and
  Σ evaptranssum equal the archived chunk's files (≤ 1e-12 relative); the step table equals the archived log's.
- **M-I2, per chunk:** the meter's domain balance reproduces W's ledger row (storage, pond and source within 1e-9 m³; the
  cell closure equals −resid_ss plus the subsurface boundary outflow within 1e-9 m³ + 1e-9 × the chunk's rain volume).

### 2.7 The driver and B (tests first)

`parflow/cases/w4b2s.py`, with stages B, L, W, F, M, E and summary. It reuses:
- W4b-2q: `_c_run`'s keywords, `c_feedback`, `k_schedule`, `c_read`, `rep_books`, `meters_from_npz`, `rep_metered_at`,
  `_obs_rep`, `tau`, `event_state`, `censored_reading`, `event_state_table`, `contact_alloc`, `wet_branch`,
  `attempt_series`, `_replay_arm`;
- W4b-2t: `v_thr`, `physical_wet`, `dry_wall_activity`, `switch_counts`, `seg_equal`;
- W4b-2n: `records_identical`, `R0_FIELDS`, `native_totals`, `part_meter`;
- W4b-2e: `full_decks_equal`.

**Tests** (`network/tests/test_w4b2s.py`), written first:
1. **M38 on synthetic inputs:** R_k and the identity; the detection of closures and reopenings, their durations and the
   open side's Ed; the areas and the layer-47 share; the activity.
2. **M38 on a mock run** that is not an L scenario (W4b-2t's drain-down from 0.8 V_max over 3 chunks, "registered",
   inactive). The storages restored from the in-memory checkpoints equal the coupler's own sub-models at each chunk start,
   and the identity holds to 1e-12 m³.
3. **W-C's and W-I1's comparators** on synthetic archives: a one-field change fails; records from the first U ≤ 0 record
   on are excluded; a one-bit deck or press change fails.
4. **The readers** on synthetic inputs, one case per label: L0–L5 and the loop reading (§3.1); F (§2.5); the acceptance
   items and the acceptance reading (§3.4); the sensitivity classes and the event-state pairing (§3.5).
5. **W's arguments** equal C2's (`_c_run`'s, built without running), apart from contact_override.
6. **The existing suites pass unchanged.**

## 3. Gates and readings

### 3.1 L — the mock (`W4b2s_L.json`)

**L0 (non-vacuity; the construction only).** All of these hold:
- on every run, every segment closes, stays closed ≥ 3 chunks, reopens, and stays open ≥ 3 chunks;
- on the active runs, for segment 0 (the segment read) and for ≥ 1 segment overall, Ed < 0 on the open side of its closure
  and of its reopening;
- on the inactive runs, Ed = 0 on every segment-iterate;
- in the sweep's active and `_wet_dry` preps, segment 0's dry wall is seepage with Ed < 0 at −1e-10.

If L0 fails, L stops there (§1).

**Notation for L1.** For a quantity x of segment 0: J_x = |x(+δ1) − x(−δ1)|, and K_x = |x(+δ2) − x(+δ1)| +
|x(−δ2) − x(−δ1)|, the summed one-sided variation (δ1 = 1e-10, δ2 = 1e-9).

**L1 (the sweep; "area"; every prep).**
- **L1a, the wet-area continuity:** J_wet ≤ K_wet and J_Ew ≤ K_Ew.
- **L1b, the switch:**
  - |J_E − |Ed(−δ1)|| ≤ K_Ew + K_E: the total jump is the dry exchange switched off;
  - |J_F − |F_dry(−δ1)|| ≤ K_Fwet + K_F, with F the total far exchange and F_wet its wet part;
  - at +δ1 and +δ2, the dry wall and far are no-flow, Ed = F_dry = 0 exactly, and L·(1 − w)·|ΔS_d| ≤ 1e-12 m³.
- **Reported:**
  - |Ed(−δ1)| and |Ed(−δ1)|/|E(−δ1)| on every prep (0 on inactive);
  - the registered jump J_E under "registered";
  - the coupled probe's far response J_Ψ under "area" and under "registered".

**L2 (the closed intervals; the "area" runs).**
- At every closed segment-iterate: `contact_dry` "noflow", and Ed = Ed_proposal = 0 exactly.
- At every closed accepted segment-chunk: part_Q(dry) = part_F(dry) = 0 exactly, and |part_dS(dry)| ≤ 1e-12 m³.
- Over each closed interval: L·|S_d(reopening) − S_d(closure)| ≤ 1e-12 m³ × its number of chunks.

**L3 (the reopenings; the "area" runs).**
- The reopened dry model starts from its closed state: its storage meets L2's interval bound.
- **Reported:** the max |Δψ| across the closed interval (the redistribution), and the first open chunk's Ed and F_dry,
  signed.

**L4 (the ledger and the books; every run).** M38's identity holds to 1e-12 m³ on every segment-chunk with both ends
checkpointed. M28 passes its registered bound, and the parts' consistency is ≤ 1e-14 m³.

**L5 (the ledger on C2's archive).** M38's identity holds to 1e-12 m³ on chunks 0–78. If not, L reads "not readable
(ledger)" (§1).

**The contract reading:** "contract holds" if L1a, L1b, L2, L3 and L4 hold. Otherwise "contract fails (<items>)".

**The loop reading.**
- **A stall** is an attempt at a transition chunk (one with an iterate crossing) that ends unconverged at 8 iterates, with
  its limiting segment switching across U = 0 at least twice from it 2.
- A stall is classified by that segment's Ed on the open side: active (≠ 0) or inactive (= 0).
- The labels:
  - **"the switch stalls the mock loop":** an "area" run has a stall at an active dry wall;
  - **"area stalls at an inactive wall":** an "area" run has a stall at an inactive dry wall;
  - **"no stall shown":** no "area" run stalls, and a "registered" run does. The mock can show a stall;
  - **"the mock does not resolve a stall":** no run stalls.
- The first two labels can both hold. Both are then reported.

**L's reading for the native stages:**
- **"proceed":** the contract holds, and the loop reading is "no stall shown" or "the mock does not resolve a stall";
- **"stop":** otherwise.

### 3.2 W (`W4b2s_W.json`)

Gates W-C and W-I1 (§2.3). **Reported:**
- the endpoints reached, the chunks, the flagged chunks beside C2's (64, 66, 71), and the halvings (0 by construction);
- the host residual to each endpoint, and the contract's observables through W4b-2a's represented reader (`c_read`);
- the evaluations, native steps and Newton iterations, and the wall time.

### 3.3 F (`W4b2s_F.json`)

As §2.5.

### 3.4 The acceptance (in E; operational and accounting; physical improvement is not read here)

| item | passes when |
|---|---|
| A1 completeness | W reaches t_b in 80 chunks on K_fo's schedule (`schedule_equal`), with no stop, no infeasibility and no native failure |
| A2 flags | 0 flags; or every flag is classified (§2.5), and F reads "flags resolved" and "bounded" |
| A3 residuals | reported only: every accepted chunk's resid_max, its fill and far maxima, and its limiting component. A converged chunk is ≤ 1 by definition |
| A4 dry closure and storage | M38 on W: L2's three conditions, on every closed segment-iterate, every closed accepted segment-chunk, and every closed interval with both ends checkpointed |
| A5 meters | M-I1 and M-I2 pass, and the metered identity is ≤ 1e-12 m³ at every endpoint |
| A6 closure | at every endpoint: the network books' residual ≤ 1e-9 m³ in total; every OBS item's closure term (c_R or nb, as W4b-2q's `_closures` gives it) ≤ τ/3; the host domain residual ≤ 0.667 L in magnitude (τ's minimum, 2 L, over 3) |
| A7 availability | transfer_gap ≤ 1e-12 m³ on every retained segment, and V_seg ≥ 0 at every boundary. Reported: the corrected segment-chunks and volume, beside C2's 327 and 41.20 L |
| A8 C_sub | M28 passes its registered bound, and the parts' consistency is ≤ 1e-14 m³ |
| A9 the ledger | M38's identity ≤ 1e-12 m³ on every segment-chunk of chunks 0–78. Reported: R_k signed and absolute, per segment and in total, cumulative to each endpoint, beside C2's (L5) |
| A10 transitions | reported only: every closure, reopening and iterate crossing (§2.2), with the open side's Ed; the remaining switch, max \|Ed_open\| and Σ\|Ed_open\|·dt; the dry-wall activity |

**The acceptance reading,** in this order:
1. **"not readable (identity)":** W-I1 fails;
2. **"incomplete (run)":** A1 fails;
3. **"not accepted (<items>)":** A4, A6, A7, A8 or A9 fails. A6's metered terms (c_R) are read only when A5 passes;
4. **"incomplete (meters)":** A5 fails;
5. **"incomplete (flags)":** A2 fails;
6. **"accepted (flags resolved)":** every item passes, with ≥ 1 flag;
7. **"accepted":** every item passes, with 0 flags.

### 3.5 The sensitivity (in E; W − C2; reported, gating nothing)

**Items:**
- every W4b-2q OBS item (totals, means and rows: P, V_F, depth, A_net, (i)–(iv) gross and net, T_c, X_c) at all 8 endpoints;
- every event item: E1 and E2 onsets and depletions per row, and the first and median onsets.

**τ** is W4b-2q's: `tau(kind, R4's value)`, from `W4b2q_E.json`.

**The classes:**
- per item: "identical" (Δ = 0), "≤ τ/3", "τ/3 to τ", or "> τ";
- per event item, by W4b-2q's event states:
  - both observed: |Δt| against τ;
  - one side right-censored: the delay bound;
  - jointly censored, or dry at rain-off: labelled, with no comparison.

**No endpoint is chosen.** For each observable, the record gives the maximum |Δ|/τ over all endpoints and where it occurs,
and every endpoint's class.

**Time histories,** per chunk boundary: ΣV and V per row; E per row; the metered classes and the allocated contact per row;
the pending water P; the set of U = 0 segments; the event states.

**The partition with the candidate's own weights.**
- At every endpoint, beside C2's: the metered host faces, and the allocated contact ((ii) by `wet_share_L47`, (iii) the
  remainder), kept apart.
- A changed (ii) allocation is reported as an allocation change. It is not read as transport through layer 47 (review §4).

**For scale only:** beside each Δ, C2 − R4 from `W4b2q_E.json`. Nothing is read from closeness to R4.

### 3.6 Predictions (registered; separate from the readings)

- **P1.** B passes on its first reading (moderate).
- **P2.** L0 passes on its first reading (moderate).
- **P3.** L reads "contract holds", and L5 passes (moderate–high).
- **P4.** L's loop reading is "no stall shown" or "the mock does not resolve a stall" (moderate).
- **P5.** W-C and W-I1 pass (high).
- **P6.** W reaches t_b with no flagged chunk (moderate).
- **P7.** No dry wall is active on W: Ed = Ed_proposal = 0 on every segment-iterate (moderate–high). The stated switch is then
  0 at every transition on W.
- **P8.** A4–A9 pass (moderate–high).
- **P9.** The acceptance reads "accepted" (moderate; it needs P6 and P8).
- **P10.** The candidate fills higher. W has ≥ 99 retained U = 0 segment-chunks, and its largest boundary volume above V_thr
  is more than 304.3 mL (moderate).
- **P11.** At t_a, W's allocated layer-47 contact out ((ii) contact) is less than 1.284 L, half of C2's 2.568 L (moderate).
- **P12.** At t_a, W's allocated contact out ((ii) + (iii) contact terms) is less than C2's 138.01 L, and W's downstream exit
  ((iv) out) is more than C2's 93.83 L (low–moderate).
- **P13.** W's subsurface intake ((ii) + (iii) gross in) stays below 1 L at every endpoint (high).
- **P14.** Every item at the endpoints 0.083–0.208 d reads "identical" (high). W-I1 implies it: C2's first U ≤ 0 record is at
  t = 0.2153 d.
- **P15.** At t_a, every comparable total and mean item except (ii) out reads ≤ τ (moderate).

A miss stays a miss.

## 4. What comes out, and the decisions it feeds (each Arik's call)

**L reads "stop"** (the contract fails, or a stall). No native window runs, and this package does not amend the rule.
- A stall at the stated switch calls for a dry-activation rule that owns the layer-47 sides (§2.1 (d)), registered first.
- A contract failure calls for a diagnosis of that failure, registered first.

**"accepted" or "accepted (flags resolved)".** The candidate is eligible as the construction for step 5 (the numerical
qualification gap). It carries:
- the stated switch, and whether W exercised it (P7). If no dry wall was active, the switch is untested on native states;
- the retained band placement;
- R_k, unbooked;
- the layer-47 ownership of §2.1 (e).

The registered contact stays every registered run's default until Arik adopts a construction.

**"not accepted" or "incomplete".** The candidate is not adopted. The failing item gets its own bounded diagnostic,
registered first.

**"not readable (identity)".** A deviation: the cause is found before anything is read.

**The sensitivity, whatever it shows,** supports no claim of better or worse physics. If W is clean and the path mismatch
persists, that separates numerical robustness from physical adequacy (W4b-2t record §8.7).

**Not on any outcome:** the ladder, W5, a placement change, or a joint tuning of capture, storage, contact and outlet.

## 5. Costs, wall caps, conduct

**Wall caps** (soft: checked at chunk ends):
- L: 30 min;
- W: 120 min (C2's cap);
- F: 120 min;
- M: 15 min.

**Total predicted:** ≈ 30 min of runs, plus B's suites.

**Conduct.**
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Long stages run under `caffeinate -s -i` on AC power.
- Nothing is pushed.

**The record:** `validation/sanity/W4b-2s_area_candidate__<date>.md`.

## 6. Not done here

- No change to the registered contact, its default, the host tolerance, the chunk rule, the relaxation or the iteration
  limit of any registered run.
- No coupler, host or ladder code change. M38 reads archives only.
- No placement, layer-47 ownership, dry-activation, storage, capture or outlet law.
- No segment-only intervention, and no further replay of W4b-2t's five attempts.
- No R4 work, no tolerance or schedule study (step 5), no construction hypothesis, no ladder, no W5.
- No re-reading of W4b-2t, W4b-2q or W4b-2c.

## 7. Deviations

**Deviation 1 (2026-10-17, at B, before L runs): the mock's parameters (§2.4).**
- **The values:** q = 0.6 m³/d per segment, n_on = 8, n_off = 10. That is 18 chunks of T.DT = 1/288 d, from V0 = 0.75 V_max.
- **How they were set.** Each trial ran the "registered"/inactive mock (§2.4) and was read only through each segment's retained
  u_sum pattern. Nothing else of these runs was looked at, apart from the wall time (3.2–4.8 s per chunk). The trials:
  - q 0.1, n_on 8, 12 chunks: no segment closed;
  - q 0.3, n_on 8, 14 chunks: segments 0–17 closed on chunk 7 only (1 chunk), and segment 18 never closed;
  - q 0.6, n_on 8, 14 chunks: every segment was open on chunks 0–1, closed on 2–10 and open on 11–13 (3 chunks);
  - q 0.6, n_on 8, 18 chunks (the values taken): every segment was open on chunks 0–1, closed on 2–10 (9 chunks) and open on
    11–17 (7 chunks).
- **Why n_off is 10, not 6.** It gives margin on the reopening. Under "area", the closed wet area is below 1, so the fill can
  drain more slowly and reopen later.
- **The sweep (L1) runs on the L mock.** That is FEEDBACK_1D at on_limit "flag", not `_mk`'s `dict(host=True)`, whose default is
  on_limit "halve".
  - The probe evaluates at attempt 0, where on_limit does not act. So its points are those of W4b-2t's construction.
  - L reports the reproduction of W4b-2t record §8.1's Ed(V_thr − 1e-10) = −3.721382977323e-4 m³/d on the wet/dry prep. This
    is a check, not a gate.

**Deviation 2 (2026-10-17, at B, before L and W): the build's reading of the registered text.** No gate, tolerance or
threshold changes.
- **(a) W-C's "the coupled header" (§2.3)** means the run's configuration keys in `run_coupled`'s out:
  - mapping, submodel_dt_frac, refine, elevation, host_tol_factor, capacity_law, min_chunk_frac, contact, seal_footprint,
    profile, picard, drain_down and t_end;
  - not its results (the wall time, the volumes);
  - `run_coupled`'s out has no contact_override key. W's record carries it as its own field, which is excluded from the
    comparison.
- **(b) W-I1.**
  - Clause 2 compares every per-boundary series of C2's `coupled.npz` in rows 0–62, the lane series along their time axis
    included. It also compares the host's ledger rows of chunks 0–61.
  - Clause 4 also covers any dump-retry deck of c0062a0 (c0062a0d<n>). It requires the same set of evaluations on both sides.
- **(c) M38's reader** is the FO coupler as `coupler_for` builds it, with K's options and C2's feedback set to host=False. It sits
  on W4b-1f's `FieldHost`, a pressure reader with no snapshot or restore. Nothing is advanced: the reader only restores states,
  reads `.storage` and evaluates `layer_weights`.
- **(d) L0's active clause** is read per active run:
  - segment 0's first qualifying cycle has Ed < 0 on the chunk before its closure and on its reopening chunk. A qualifying cycle
    is a closure, then ≥ 3 closed chunks, a reopening and ≥ 3 open chunks;
  - and ≥ 1 segment meets the same condition.
- **(e) When a dry wall counts as active.** For a stall (§3.1) and for F (§2.5), it is active when Ed or Ed_proposal ≠ 0 at any
  of the limiting segment's iterates off U = 0 in that attempt. This is W4b-2t's `dry_wall_activity` criterion.
- **(f) A6.** The nb terms and the host domain residual come from W4b-2a's reader books, which need no meter. So they are read
  whether or not A5 passes. Only the c_R terms wait for A5.
- **(g) P13.** The subsurface intake is the OBS items ii_in + iii_in in total: the common partition's gross in, W4b-2q's (ii) +
  (iii) gross in.
- **(h) F's effect** is read on the increments after t_kf, because before t_kf the continuation is W itself.
- **(i) A check added at B.** E's readers run on C2's archive and reproduce F2 and F4. M38's identity is not computed there: it is
  L5's.
