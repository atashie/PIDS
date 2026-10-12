# W4b-2e pre-registration — the empty transition: the RC replay identity, the interface map at the first limit chunks, and one strictly under-relaxed comparator

**Date:** 2026-10-11, registered before any build or run.

**Parent:** the W4b-2n record (`validation/sanity/W4b-2n_numerical_probes__2026-10-09.md` §12–13) and its two Codex
reviews (`validation/sanity/W4b-2n_critical_review__2026-10-10.md`, `…_followup_critical_review__2026-10-11.md`, both
untracked). This package is the follow-up review's pathway steps 2 and 3 (record §13.4):
- "Fresh-process unchanged-physics RC checkpoint replay, with the new logger. Require trajectory, ledger and window
  identity before comparing an RC candidate."
- "Empty-transition map probe and one relaxation-only comparator. Distinguish contact-branch inconsistency from the
  particular extrapolation path. If inconclusive, keep that conclusion rather than declare nonexistence of a fixed point."

**Approved by Arik 2026-10-11:** "proceed", on the reply that recommended "steps 2 and 3 as one preregistered package,
with step 2 as its identity gate; the event budget alongside; step 4 registered only once step 3 has read".

**Status:** FINAL when committed. Deviations go in §7 before the affected gate or reading is evaluated.

**Landed 2026-10-12:** record `validation/sanity/W4b-2e_empty_transition__2026-10-12.md`. Gate I, M0 and every registered reading as predicted (P1–P6 hit); the combined reading is "the extrapolation path" on both windows. Deviations 2–3 were logged with the build, before any run.

**Label.** W4b-2e ("the empty transition"). It changes no physics and no registered algorithm. The comparator is a
diagnostic, not a candidate: whatever it reads, nothing here adopts a setting. **W4b-2 does not pass and W5-i is not
readable; both stand.** No W4b-2, W5-i or W4b-2n gate or reading is re-read.

**Archive:** `~/parflow-runs/w4b2e/` (fresh). W4b-2n's archive (`~/parflow-runs/w4b2n/`) is read only. Units: m³ unless
stated; 1 L = 1e-3 m³; rates in m³/d; pressures and heads in m; a scaled residual is a pressure or head over tol_p.

**Not in this package:** the archived FO / RC event budget and the featureless tolerance pair (record §13.4 step 5).
Both are independent of this package and get their own registrations. The water-limited candidate (step 4) is
registered only after this package reads.

## 0. What this package is

Three bounded steps on the two first limit chunks W4b-2n found at the dry-loam first wetting: D_fo's chunk 18 and
D_rc's chunk 19.

1. **I: identity.** Each window is replayed from its archived checkpoint, in a fresh process, with unchanged physics and
   the event stream. The replay must reproduce D's window exactly: trajectory, ledger and window. FO's replay passed a
   weaker version of this gate in W4b-2n (records and times only); RC's has never been run. This also re-establishes
   that the current code, including this package's build, still reproduces the registered loop.
2. **M: the empty-transition map probe.** From each window's restored chunk-start state, the interface map is evaluated
   at registered trial points along one ray of channel volumes, at a fixed far pressure:
   - **the local map:** the far pressures held fixed, no host evaluation. It measures the contact discontinuity at
     V = 0;
   - **the coupled map:** with the host's response. It measures how the far pressures respond across the transition.

   A root of the local map is not a fixed point of the coupled map, and neither probe searches for one.
3. **C: one comparator.** Each window is replayed with one change to the registered loop: the Aitken weight's upper
   clamp, 1.5 → 0.95 (strict under-relaxation). It asks whether removing the extrapolation into the empty branch lets
   the first limit chunk converge.

**The question:** is the failure at the first limit chunks a contact-branch inconsistency at V = 0 that any
extrapolation reaching zero exposes, or does the loop fail even when no iterate reaches zero?

### 0.1 Facts from the code and the archives, read at registration (NOT predictions)

**F1. The contact rule and the residual** (`coupler.py`).
- `contacts()`: a segment gets the head contact when V_mid > 0 and its submerged weight S > 0; otherwise no-flow.
- `layer_weights()`: the fill's capillary fringe gives S > 0 for any V > 0. So every positive volume, however small,
  takes the head contact; round-off cannot empty a segment above underflow.
- The wet fraction tends to 0.443350 as d → 0⁺ (record §12.2): the bottom's 0.285714 plus the fringe's 0.157635.
- The iterate is x = (V_mid, Ψ): the segments' mid-chunk volumes and their far band-layer pressures. Its residual
  vector is [(h(V_mid_out) − h(V_mid)) / tol_p per segment (`fill:<sid>`), (Ψ_out − Ψ) / tol_p per band layer
  (`far:<sid>:<j>`)]. tol_p = 2e-4 m.
- `aitken_omega` clamps ω to (0.05, 1.5) (`FEEDBACK_1D`: ω0 0.5, max_iter 8, on_limit "halve", max_halvings 2,
  host True). The update is V_mid ← V_mid + ω (V_mid_out − V_mid), and the same for Ψ.
- The network solver caps each substep's exchange at min(E, V_n/dt + I) (`solver.py:114`). `_correct` re-advances a
  capped segment's wet sub-model under a flux wall equal to the accepted net (record §13.3).

**F2. The two windows** (`~/parflow-runs/w4b2n/`, `W4b2n_D_<run>.json`, `<run>/iterates.json`, `<run>/coupled.npz`).

| | FO (`D_rc_fo`) | RC (`D_rc`) |
|---|---|---|
| segments | 19 channels | 20 channels + the drywell (index 20) |
| k\* (first limit chunk) / checkpoint | 18 / `checkpoints/c0019.npz` | 19 / `checkpoints/c0020.npz` |
| window | t 0.060760 → 0.063364 d, 3 chunks, all flagged | t 0.059892 → 0.062496 d, 3 chunks, all flagged |
| evaluations in the window | 72 (24 per chunk) | 72 |
| attempt 0 at k\*: dt / channel inflow | 0.003472 d / 0.398223 (19 channels > 0) | 0.003472 d / 0.199189 (19 of 20 channels > 0; channel 19 link-fed) |
| network volume at k\*'s start | 0 | 0 |

**F3. Attempt 0 at k\*.** Sums over channels.
- **The empty branch (no-flow).** The output volume is u = V_mid_out. For FO it is 6.9132e-4 (2.50e-5 to 4.64e-5 per
  channel). For RC it is 3.4299e-4 (8.4e-8 to 1.82e-5 per channel); RC's drywell u is 2.80e-6.
- **The wet iterates (head):**
  - V_mid_out = 0 on every channel, and the accepted exchange equals the inflow exactly;
  - the proposal is 1.377–1.400 (FO) and 1.492–1.499 (RC), so every channel's proposal exceeds its inflow by at least
    0.0506 (FO) / 0.0618 (RC);
  - the wet fraction is 0.44335–0.44695;
  - RC's drywell takes the head contact with proposal 0.0632 and accepted 0.
- **What limits the residual.** It is limited by a far component on every iterate. The fill components are ≤ 14.64
  scaled (2.9 mm) on FO's iterates and ≤ 5.75 on RC's. The far components are ≥ 37.8 (FO) and ≥ 8.66 (RC).
  - **FO:** empty 17822 / 149.8 / 153.6; wet 8911 / 147.1 / 75.2 / 50.3 / 37.8 (it 7, `far:15:0`).
  - **RC:** empty 26598 / 935.2 / 935.2; wet 13299 / 8.657 (it 2, `far:20:42`, the drywell) / 45.9 / 43.6 / 45.9.
- **Ψ_ref**, the reference far pressure, is the Psi_in of attempt 0's wet iterate with the smallest resid_max: FO it 7
  (37.83) and RC it 2 (8.657).

**F4. The returns to the empty branch** (W4b-2n `W4b2n_review.json`).
- Every return after an attempt's first iterate came from an Aitken update with ω ≥ 1: 20 / 20 (D_fo), 26 / 26 (D_rc)
  and 18 / 18 (R at ×0.1). The smallest such ω was 1.00000003.
- Every return landed at a negative channel V_mid.

**F5. The stricter identity is attainable.**
- W4b-2n's FO replay (`R_f1`, code 99871e0) already satisfies every clause of gate I (§3.1) against D_fo, checked at
  registration:
  - the 3 host ledger rows;
  - every per-chunk series in `coupled.npz` from row 1 (row 0 is the start's placeholders), the lane arrays
    column-wise;
  - `press`, `satur` and `pond`;
  - all 72 native evaluations' decks and pressure outputs.
- Since then the coupler gained the event stream and the accept / chunk-commit split. Both only emit, and the tests show
  them bit-identical.

**F6. Costs.** FO's R_f1 window took 184 s (72 evaluations, 296 native steps, 311 Newton iterations). D_rc took about
3.1 s per evaluation (506 s for 164).

## 1. Stages and order

**B → I → M → C → summary.** Each stage runs in its own process, under `caffeinate -s -i` on AC power, in a fresh
directory (an existing one is moved aside, never overwritten). A JSON, once written, is not rewritten.

| stage | what | cost (predicted) |
|---|---|---|
| B | build M30 (the clamp), M31 (the probe) and the driver (tests first) | — |
| I | each window replayed from its checkpoint at factor 1, unchanged physics, the event stream on | ≈ 3 + 5 min |
| M | the local map (13 points) and the coupled map (5 points + 2 identity points) per window | ≈ 2 min |
| C | each window replayed with the Aitken clamp (0.05, 0.95) | ≈ 3–6 + 5–10 min |

**If gate I fails** on either window: stop. Log a deviation, find the cause and re-run I before M or C. A failed I
means the current code no longer reproduces the registered loop, and nothing downstream is comparable.

## 2. Constructions

### 2.1 M30 — the Aitken clamp as a setting

`feedback["clamp"]` is passed to `aitken_omega`. The default (0.05, 1.5) is the registered one and is bit-identical to
the current code. Nothing else in the loop changes.

**The comparator's clamp is (0.05, 0.95).** Fixed here, before any run, for three reasons:
- With ω < 1 the update keeps (1 − ω) ≥ 5 % of the previous trial. A channel whose V_mid is positive therefore stays
  positive whatever its output (V_mid_out ≥ 0 always).
- No registered-loop step with ω < 0.95 changes. Every observed return to the empty branch came from ω ≥ 1 (F4).
- It is not tuned. It is the one comparator Codex asked for ("explicitly test a strictly under-relaxed update"),
  registered before any run.

Over one attempt (≤ 7 updates) the smallest V_mid a positive trial can reach is 0.05⁷ ≈ 7.8e-10 of its first wet
value, far above underflow. F1 shows no round-off emptying above underflow.

**What stays as registered:** max_iter 8, tol_p, ω0 0.5, the lower clamp 0.05, `on_limit` "halve", max_halvings 2,
host True, the pending-delivery convention, the chunk rule, the host tolerance (factor 1) and the stop rule. The
residual is the map's own undamped residual (output minus input), so a small step cannot pass for convergence. There is
no storage floor.

### 2.2 M31 — the map probe

**The hook.** `Coupler.run(..., probe=fn)`, on a run started from a checkpoint.
- At the run's first chunk, attempt 0, the hook fires before any iterate. It fires after the loop has set up that
  attempt: dt, the inflow, the sub-models' and the host's chunk-start states, and the chunk-start far pressures Ψ0.
- It calls `fn(evaluate, info)`, where info holds t, dt, V, the inflow, Ψ0 and the residual's names.
- **`evaluate(V_mid, Ψ, host)`** returns one iterate record, M17's fields plus the residual vector.
  - It is computed by the same code the loop runs for an iterate: the contacts at (V_mid, Ψ), the sub-models, the
    network and `_correct`. When `host` is true, the host step and Ψ_out follow.
  - Every call starts from the restored chunk-start state: the sub-models restored, and the host restored from its
    chunk-start snapshot after any host evaluation.
- **After `fn` returns,** the run ends without booking anything: no chunk commit, no series row, no ledger entry.
- **To make the identity structural,** the loop's single-iterate body is factored into one function that both the loop
  and `evaluate` call. Gate I shows the factored loop unchanged, and M0 shows the probe equal to the loop.

**The local map** is `evaluate(V_mid, Ψ, host=False)`. Its Ψ_out is Ψ, so its residual is the fill part alone.
**The coupled map** is `evaluate(V_mid, Ψ, host=True)`. At equal inputs the two must agree on every
network / sub-model field (a test).

### 2.3 The trial points (fixed here)

Per window, at k\*'s attempt 0 (dt 0.003472 d, the registered inflow):
- **The ray:** V_mid(s) = s·u, where u is D's attempt-0 iterate-0 V_mid_out (F3; the drywell's entry included).
- **Ψ = Ψ_ref** (F3) for every ray point.
- **The local map:** s ∈ S_L = {0, 1e-6, 1e-5, 1e-4, 1e-3, 1e-2, 0.1, 0.3, 1, 3, 10, 30}, 12 points.
  - s = 30 keeps every channel below a third of its capacity: 30·max u ≤ 1.4e-3 m³, against about 4.9e-3 m³ per
    segment.
  - s ≥ 1e-6 keeps every channel's trial volume ≥ 8e-14 m³.
- **The coupled map:** s ∈ S_C = {0, 1e-6, 1e-4, 1e-2, 1}, 5 native evaluations.
- **The identity points** (M0), local and coupled: D's attempt-0 iterates 0 and 1, with their archived (V_mid_in,
  Psi_in). That is 2 more native evaluations.
- **The budget:** 7 native evaluations per window, 14 in all, plus 26 local evaluations (no native solve). Nothing else
  is evaluated, and no point is added after a reading.

### 2.4 The driver and B (tests first)

`parflow/cases/w4b2e.py`, with stages I, M, C and summary. It reuses W4b-2n's construction (`w4b2.v4_kw("loam", "dry",
kind, "L1")`), readers and comparators. `run_coupled` gains `probe` (passed to `Coupler.run`) and `feedback`
overrides. **Tests** (`network/tests/test_w4b2e.py`), written first:
1. **The clamp:** passing the default is bit-identical to not passing it. With (0.05, 0.95), no ω_in ≥ 0.95 occurs and
   no positive channel trial reaches V ≤ 0.
2. **The probe on a mock chain**, with host evaluations on a snapshotting mock host:
   - `evaluate` at the loop's iterate-0 and iterate-1 inputs reproduces the loop's records bit-for-bit;
   - a repeated call, and calls in reverse order, give identical records;
   - the local and coupled records agree on every network / sub-model field;
   - after the probe, nothing is booked and the host clock is the chunk start's.
3. **The refactor:** every existing feedback-loop test passes unchanged (including the W4b-2n stream and sink tests).
4. **The readings** (§3), on synthetic inputs, one case per class.
5. **The window identity** (§3.1) on synthetic archives. A one-bit change in any compared array, row or press file fails
   it.

## 3. Gates and readings

### 3.1 I — identity (`W4b2e_I_fo.json`, `W4b2e_I_rc.json`)

Each window is replayed from its checkpoint at host factor 1 with `FEEDBACK_1D`, to D's window end (the stop rule's
`window`), with the event stream on. The stream's header carries the checkpoint's path and SHA-256.

**Gate I passes on a window when all of these hold against D's window:**
1. **Trajectory, records:** the replay's iterate records equal D's for chunks k\*…end on every R0 field (W4b-2n
   `R0_FIELDS`), in order.
2. **Trajectory, native:** every native evaluation's deck (StopTime, ICPressure) and pressure output is byte-equal to
   D's same-named one, with none missing.
3. **Window:** the replay's times equal D's times from k\*.
4. **Ledger, host:** the per-chunk host ledger rows (`rows`) equal D's rows from k\*, field by field.
5. **Ledger, coupler:** every per-chunk series in `coupled.npz` equals D's from row k\* + 1, against the replay's from
   row 1 (the lane arrays column-wise). The end fields `press`, `satur` and `pond` are equal.
6. **The stream:** one acceptance and one chunk commit per chunk, `end` "stopped" (window), and the stream's records
   equal the in-memory records.

### 3.2 M — the map probe (`W4b2e_M.json`)

**Gate M0 (the probe's identity), per window.** The four identity evaluations reproduce D's attempt-0 iterates 0 and 1
bit-for-bit:
- **local:** inflow, V_mid_in, V_mid_out, E, Ew, Ed, F, the proposals, accepted, gap_m3, wet_frac and contact;
- **coupled:** those plus Psi_in, Psi_out, resid_raw_m, resid_scaled, resid_max and capture_diag_m3.

**Also checked:** the hook's Ψ0 equals D's iterate-0 Psi_in. If M0 fails on a window, that window's M readings are
"not readable (probe identity)".

**Reading M1, the local map at fixed far pressure.** Per window, on the ray (S_L). The terms:
- the branch vector, B(s);
- the channel sums V_out(s) = Σ V_mid_out and U = Σ u over the channels with u_k > 0;
- the signed fill residual, r_fill(s) = the fill component of largest magnitude;
- per segment in head contact: the proposal E_k(s) against the accepted A_k(s).

The conditions:
- **(a) A jump at zero.** |r_fill(0)| > 1 and |r_fill(1e-6)| ≤ 1.
- **(b) The cap binds on the head side.** For every s > 0 and every head-contact segment, E_k(s) > A_k(s).
- **(c) No ponded root on the sampled ray.** For every s > 0, V_out(s) < s·U.

The reading:
- **"inadmissible corner"**: (a), (b) and (c) all hold. At fixed far pressure, the head branch's only consistent
  limit on the ray is V → 0⁺ with the supply accepted, and the registered rule assigns V = 0 itself to the no-flow
  branch.
- **"ponded root"**: V_out(s) ≥ s·U for some sampled s > 0. A positive-volume fill fixed point exists on the ray at
  this far pressure.
- **"neither"**: otherwise. It is reported as found; nothing is inferred beyond it.

**Reading M2, the coupled map's far response.** Per window, on the ray (S_C), with Ψ_ref. All values in m and scaled.
- **J**, the far jump: max_j |Ψ_out,j(0) − Ψ_out,j(1e-6)|.
- **K**, the far variation on the head side: max over the pairs (1e-6, 1e-4) and (1e-4, 1e-2) of max_j |ΔΨ_out,j|.
- **Also reported:** the full scaled residual at every point, its maximum component and name, and the fill / far split.
  The residual at s = 1e-6 says how close Ψ_ref is to a far fixed point at the corner.

The reading:
- **"discontinuous at zero"**: J > tol_p and J ≥ 10·K. The far response jumps between the empty branch and the head
  branch's 0⁺ limit, and varies little above it.
- **"continuous"**: J ≤ tol_p.
- **"not separable"**: otherwise.

### 3.3 C — the comparator (`W4b2e_C_fo.json`, `W4b2e_C_rc.json`)

Each window is replayed from its checkpoint at factor 1 with `FEEDBACK_1D` plus `clamp` (0.05, 0.95), to D's window
end, with the event stream on. The comparison is against D's window, which gate I shows the current code reproduces.

**Reading C1, the first limit chunk k\*.** It has the same start state, dt and inflow as D's attempt 0. The reading is
one of:
- **"converts at attempt a"** (a = 0, 1, 2): k\* is accepted with its residual ≤ 1 after a halvings;
- **"flagged (contracting)"** or **"flagged (not contracting)"**: all three attempts fail. It is "contracting" when the
  last attempt's scaled maxima fall at every step over its last four iterates;
- **"infeasible"**: a native failure the ladder cannot recover;
- **"cost-limited"**: the wall cap.

**Reading C2, the window.** Flagged chunks over chunks (the comparator's own schedule; D's is 3 of 3) and the final
residuals.
- **The empty-branch returns:** iterates after an attempt's first with every channel no-flow while the channels'
  inflow > 0. Mixed iterates are counted apart.
- **By construction (§2.1) the returns must be 0.** A nonzero count is a construction failure: C is "not readable
  (construction)", and it is logged as a deviation.

**Reading C3, cost.** At k\*: evaluations, native steps and Newton iterations, against D's (24 evaluations). Over the
window: the same against I's replay. Wall times are reported and not compared across processes.

**Reading C4, the state and the books.** Reported; it gates nothing.
- the smallest channel V_mid_in on any iterate (expected ≥ 0);
- at k\*'s accepted iterate: Σ accepted against Σ inflow over the channels, and V_end. Accepted = inflow with V_end = 0
  is the water-limited signature;
- M28's C_sub on the comparator's part series;
- the coupler ledger's resid against I's replay.

**The combined reading, per window:**
- **"the extrapolation path"**: C1 converts and the returns are 0. The registered loop's failure at k\* came from
  extrapolating into the empty branch.
- **"the far contraction"**: C1 flagged, the returns 0. Removing the extrapolation is not enough; the far components
  do not converge within the budget.
- **"not readable (…)"**: identity, construction, infeasible or cost-limited.

### 3.4 Predictions (registered; separate from the readings)

- **P1.** Gate I passes on both windows.
- **P2.** Gate M0 passes on both windows.
- **P3.** M1 reads "inadmissible corner" on both windows.
- **P4.** M2 reads "discontinuous at zero" on both windows, with J ≥ 10·tol_p.
- **P5.** C1 converts on both windows: RC at attempt 0 (confidence high), FO at some attempt (confidence moderate).
  The combined reading is "the extrapolation path" on both.
- **P6.** RC's k\* converges within 8 evaluations, against D's 24.

A miss stays a miss.

## 4. What comes out, and the decisions it feeds (each Arik's call)

**I passes.** RC's checkpoint replay is established, and RC comparisons become admissible. **I fails:** stop (§1).

**M and C together:**
1. **"Inadmissible corner" + "discontinuous at zero" + "the extrapolation path" on both windows.**
   - The first-wetting failure is the branch rule at V = 0 exposed by extrapolation. The water-limited corner is the
     continuous limit of the head branch with the cap, and it is reachable from above.
   - The step-4 candidate can then be specified (record §13.3) either as an explicit water-limited contact at V = 0
     with supply, or as a projected / under-relaxed interface update. The two are a physics-side and a solver-side
     treatment of the same corner.
   - Either way it needs §13.3's full specification, and the flux distribution over the contact (0.443 of the wall,
     the fringe included) remains a physical choice to defend.
2. **"Inadmissible corner" + "the far contraction".** The branch is not the whole failure. The candidate must also
   address the far response: acceleration, budget, or the coupling's formulation. The probe's M2 numbers locate it.
3. **"Ponded root".** A positive-volume fixed point exists at Ψ_ref, and the extrapolation path missed it. The
   diagnosis changes; the candidate is reconsidered from the trace.
4. **Mixed across the windows** (e.g. FO "far contraction", RC "extrapolation path"). Reported per window. Neither
   window's reading is generalised to the other.

**What the readings will not establish:**
- whether the corner state is physically right: the accepted flux spread as a flux wall over the head contact's
  0.443 of the wall is the registered contact's distribution, not a validated one;
- behaviour past the windows: the rest of the first wetting, rain-off, rewetting;
- the dry-loam runs to completion, or any V4 / V8 / W5 decision quantity;
- that a fixed point does or does not exist anywhere off the sampled ray.

## 5. Costs, wall caps, conduct

**Wall caps:** I 30 min per window, M 20 min, C 45 min per window. A capped run is "cost-limited" (M29 (b) (ii)).
**Total predicted:** ≈ 25 min of runs.

**Conduct.**
- This prereg is committed before any build or run, and the tests come before the code.
- A deviation is logged in §7 before the affected reading.
- Every number in the record is read from a named archive file.
- Run directories are fresh, and a JSON once written is not rewritten.
- Long stages run under `caffeinate -s -i` on AC power (`pmset -g batt` checked first).
- Nothing is pushed.

**The record:** `validation/sanity/W4b-2e_empty_transition__<date>.md`.

## 6. Not done here

- No water-limited candidate (step 4). It is registered after this package reads, with record §13.3's specification.
- No forcing-preserving subdivision. Halving keeps the registered pending convention.
- No change to the host tolerance, the contact rule, the fringe or the chunk rule.
- No run past the two windows.
- No event budget and no featureless tolerance pair (independent; separate registrations).
- No W5 work.

## 7. Deviations

1. **(2026-10-11, before any build or run) F5 overstated.** F5 says W4b-2n's `R_f1` satisfies "every clause of gate I".
   It satisfies clauses 1–5. Clause 6 checks the event stream, which `R_f1` predates (schema 1). No gate, reading or
   prediction changes.
2. **(2026-10-12, during B, before any run) Gate I clause 5's lane arrays are cumulative.**
   - `lane_all` / `lane_gap` in `coupled.npz` are `lane_series(rows, cols)`: the cumulative edge outflow over the host's
     own rows, starting at (0, 0). A replay's host starts with no rows, so its lane arrays start at zero. D's carry the
     outflow before the window.
   - For FO that outflow is 0 at k\*, so the registered column-wise comparison is exact (F5's check passed on it). For RC
     it is 1.474e-4 m³ (`lane_all[1, 19]` of `D_rc/coupled.npz`), so a column-wise comparison would fail by construction,
     whatever the replay did.
   - **Changed:** each lane array is compared bit for bit with `lane_series` of D's window rows (rows k\* onward), with
     the columns `run_coupled` uses (`w4b_ladder.lanes`). Clause 4 already compares those rows field by field.
   - **Checked at the change, archives read only:** `lane_series` of D's full rows reproduces D's stored lane arrays
     bit for bit on both windows. On W4b-2n's FO replay `R_f1`, the new form and the column-wise form both pass.
   - No other clause, gate, reading or prediction changes. A synthetic test (`test_w4b2e.py`) shows the column-wise form
     failing and the new form passing when D has outflow before the window.
3. **(2026-10-12, during B, before any run) Count and wording slips; clarifications.**
   - §1's "the local map (13 points)" and §2.3's "26 local evaluations" are wrong. The local evaluations per window are
     S_L's 12 ray points plus the 2 identity points: 14 per window, 28 in all. The native evaluations stay 7 per window
     (14 in all). Nothing evaluated is added or removed: S_L, S_C and the identity points are as listed.
   - §2.4 test 1's "no ω_in ≥ 0.95 occurs" should read "no ω_in > 0.95". The clamp's upper bound is attained, so ω = 0.95
     itself occurs. The test checks ω_in ≤ 0.95.
   - **Clarifications (implementation, not changes):**
     - The wall caps are soft, as in W4b-2n: checked at chunk ends.
     - M has no chunk end, so a probe over 20 min is reported `cost_limited` after it returns.
     - C1's "cost-limited" is the wall cap ending the run at k\* itself (the stop rule's `wall_cap` at chunk 0).
     - A probe record has `it` = None and `probe` = {index, host}: it is not a loop iterate.

**Review integration (2026-10-12, after landing).** Codex's review
(`validation/sanity/W4b-2e_critical_review__2026-10-12.md`, untracked) is integrated in the record's §10. No gate,
reading, prediction or cited archive changed; the summary recomputed from the stage JSONs equals `W4b2e_gates.json`.
Notes against this prereg:
- **§3.2's third M1 label asserted more than its test.** "ponded root" (V_out(s) ≥ s·U at some sampled s) was read as
  a positive-volume fixed point on the ray. A channel sum cannot establish a root of a vector map: u = (1, 1) with
  T(s u) = (2, 0) passes it with no root. The classifier's label is now "aggregate non-depletion" (a root search is
  warranted, none is established). Neither window took that branch, so M1 is unchanged. Condition (c) excludes a root at
  the sampled points only.
- **§2.2's probe contract** ("the host restored after a host evaluation") held on the successful path only. A failed
  evaluation now restores the host too and re-raises its own exception. Every archived probe evaluation succeeded.
- **Gate I clause 2 and M0's reported native comparison** read two deck keys and `press.00001`, not the complete deck.
  The complete decks were compared afterwards, read only, and are byte-equal (72 of 72 per window; M0 2 of 2). The gate
  is unchanged.
- **§4's decision wording:** the 0.95 clamp is a diagnostic comparator, not one of two interchangeable treatments. The
  candidate is an explicit water-limited extension at exact zero (record §10.2, §10.7).
