# Registration: architecture comparison (2026-12-14 to 2026-12-28)

**Status:** revision 3, 2026-12-14. The executing session filled the items marked **[E]** (`1ea412b`); the reviewer revised §4 to §7
on its objections. **Binding for arm B from 2026-12-15:** the executing session (`pids-03`) reports that Arik told it that day
"you build Arm B" (said in that session; the reviewer did not see it first-hand). Day 1 = 2026-12-15, day 5 = 2026-12-19. **Decision behind it:** Arik, 2026-12-14, option A of
`docs/strategy/2026-12-14-strategic-review.md` §5: freeze the restart-sidecar line and compare approaches for two weeks.

## 1. Question

Does the slow agreement between network and host (W4b-3f: error falls 4 to 5 % per round at 207 intervals) come from
solving them as two codes that exchange numbers? If so, which replacement is the cheapest route to a design tool?

## 2. Freeze

No new package on the restart-sidecar line until this comparison is read. Its code, records and archives stay as they are.
The line is not retired; the stop rules in the strategic review §5 are applied at the end.

## 3. Cases (3 m x 4 m boxes, existing references, nothing re-derived)

**[E] filled 2026-12-14 by the executing session.** Each line cites its source. "W4b-2 prereg" is
`docs/plans/2026-10-05-W4b-2-transfer-V8-V4-N-prereg.md`.

| Case | Rung and event | Observable and tolerance, as registered | Reference files |
|---|---|---|---|
| C1 | V4, RC drywell, dry clay (ψ_i −150 m); 0.5 m/d × 0.6 d, then 0.3 d; t_end 0.9 d | R_RC > R_FO for clay dry (one clause of the V4 criterion); R_RC against 2.7702 m³ and the RC − FO contrast against +47.9 % reported | `rc_clay_dry_ref.npz` (RC, R 2.7702 m³); `rc_clay_dry_ctl.npz` (FO control, R 1.8730 m³) |
| C2 | V8 open (sb1), clay pad, hydrostatic IC (water table 0.35 m); 0.5 m/d on [0, 0.3) and [0.5, 0.8) d; t_end 1.1 d | CQ_2 / CQ_1 ∈ [1.07, 1.37] (reference 1.2225) and S_eq(0.50) ≥ 0.98 (reference 0.9870) | `bp1_2s_open.npz` |
| C3 | V2b, loam pad, amputated trench (sb3), hydrostatic IC; 0.5 m/d × 0.6 d, then 0.3 d; t_end 0.9 d | Gap-lane arrest at 0.9 d inside T′ = [142.8, 155.1] L (arrest_ref′ 148.961 L) | `bp0_loam_base.npz`, `bp0_loam_amp864.npz`; the target T′ from `~/parflow-runs/w4b1g/W4b1g_Tdense.json` |

**sha256** (files in `validation/sanity/reference_series/` unless a path is given):
- `rc_clay_dry_ref.npz` b38482c698003d63719c05bd1293bac22cabdd7205e415083df1a3633617a2aa
- `rc_clay_dry_ctl.npz` cb32adc2ff6d513fe5dbb1d3488a21d93b350278a7fba2f3ad6247b5ce507b37
- `bp1_2s_open.npz` 412b46c7847f4fe3d2c4dd286a55e711bab99dd2744b9fba7f1d7d685dbcbadb
- `bp0_loam_base.npz` becc08ea5af024000f3b1ca3c192f6b361aa64975027789f62d6f74360cbe3be
- `bp0_loam_amp864.npz` 3c5c87bfa9304b4faa58630f8b1f8e800f59ab68a405350cf927035dbda73308
- `~/parflow-runs/w4b1g/W4b1g_Tdense.json` e5db64e2eaeaf4a6c2a590740e0d5a6dc94c9cb70e032b8c717ef6ddd16a9d96 (10× time-refined
  reruns of the C3 decks; not in `reference_series/`; `w4b1g` is not yet on the list of archives that are never cleaned)

**The observables, as their sources define them:**
- **C1, R.** The θ-integrated moisture gain over the soil at t_end, without the channel and drywell fill
  (`feature_analysis.soil_recharge`; W4b-2 prereg §0.3, line 71). On the represented side: the host's storage change over
  the soil cells (`2026-11-23-W4b-3-transfer-rungs-prereg.md` §2.4, line 130; `w4b2.recharge` with `v4_soil_mask`). The FO control is a different
  construction: terrain-following grid on, a seepage face on y = W, the 0.35 m toe drop, no drywell (W4b-2 prereg §0.3).
- **C2, CQ.** On the reference: ParFlow's y-face Darcy flux through the fill at the plane y = 4.2 (`plane_flux_from_vely`),
  CQ_1 over (0, 0.50) d and CQ_2 over (0.50, 1.00) d (W4b-2 prereg §0.2, lines 54–55). On the represented side: the
  cumulative network link volume from the [18, 19, 20] segment to the row-21 segment (§2.2, line 209).
- **C2, S_eq.** S_eq(t) = 1 − (S_drain − V_tot(t)) / P_box, with V_tot = V_net + ΔS_top (the M26 contract: the network plus
  the storage gain of the open top cells over the fill), S_drain 0.2298 m³ and P_box 0.49450 m³ (§2.2, lines 211–218).
  The reference's own observable is the mean θ/φ_f over the fill box (`vessel_S`).
- **C3, arrest.** The gap-lane outflow of the featureless base run minus that of the amp864 feature run at 0.9 d, on
  ParFlow's `overlandsum` lanes: 3166.902 − 3017.941 L = 148.961 L (W4b-1g record §1, lines 135–149). The band is ± 10 %
  of the deficit around it (c′ 0.709). On the represented side: the matched featureless control minus the coupled run on
  the host's `overlandsum` gap lane (scoped baseline §1, lines 32–36).

**Corrections to the draft's one-line summaries:**
- **C1.** "Ordering and signs gate" is a four-case criterion: R_RC > R_FO in all four cases, clay R(dry) > R(wet), loam
  |R(dry) − R(wet)| / R(wet) < 0.05, magnitudes reported (plan §5 line 313; W4b-2 prereg §3.2 line 384). One case reads
  only its own clause, R_RC > R_FO. That clause needs a represented FO run, which is a second construction (above).
- **C2.** "Vessel ≥ 0.98 full in the gap" is S_eq(0.50) ≥ 0.98 by the formula above (W4b-2 prereg line 381). The ratio
  tolerance in the draft is correct (plan line 316). The plan's V8 also has a blocked clause (sb3, storm-2 gain ≤ 0.05,
  reference 0.0166, `bp1_2s_amp.npz`). C2 does not include it.
- **C3.** "0.77 × S_drain, ± 10 % of the deficit" is the plan's line 311, and it is superseded. Its band [157, 167] L came
  from a Manning reconstruction on 0.015-d frames that read about 10 L high. Arik adopted T′ as V2b's target with the
  scoped baseline on 2026-10-04 (plan §12 line 525; `2026-10-04-scoped-baseline-M23-M26.md` line 35; W4b-1g record lines
  147–149).

Tolerances and observables are those above. They are not changed after a result.

## 4. Arms

| Arm | Work | Who | Budget |
|---|---|---|---|
| A | Current sidecar. No new runs. See §4.1 for what it has on each case | reviewer | 0 |
| B | Monolithic prototype: network storage, the radial wall sub-models and the exchange in one Newton system with a finite-volume Richards host (ParFlow's discretization and overland scheme) and a surface-ponding unknown. Sparse matrices, analytic Jacobians, Python, reusing the `pids_network` closures. New directory `prototype/monolithic/`; nothing existing is edited | executing session | 10 working days, fixed |
| C | ATS: capability check from its documentation only (unstructured mesh, local refinement, one surface-subsurface solve, internal sources or embedded features). An install is a separate decision after the check | reviewer | 2 days |
| D | Upscaled dense network, paper study: what a unit-cell solution would have to supply, and which existing reference runs could test it | reviewer, with a Codex read | 3 days |

Who does what is the reviewer's default and Arik may change it.

### 4.1 What arm A has

Arm A is two configurations of the same sidecar. The October coupler (W4b-2, before G2) accepted flagged chunks and went on.
G4 stops on flags. Verified against `W4b3e_A1.json`, `W4b3e_A3.json` and
`validation/sanity/W4b-2_transfer_V8_N_V4__2026-10-05.md` (§1.1 lines 83 to 87; §3.1 line 196; §0 item 4).

| Case | October coupler (flagged chunks accepted) | G4 (stops on flags) |
|---|---|---|
| C1 | Completed, 4 flagged chunks accepted. R 2.8369 m³ against 2.7702 (+2.4 %), 3,657 s. Failed its run gate: host books −0.19 % of rain (the featureless control −0.63 %), and a closure meter later found degenerate | W4b-3e A3: stopped on flags at 0.437 d of 0.9 d, 39 flagged chunks, 11,280 s. No R |
| C2 | Completed at L1 and L2, 4 and 2 flagged chunks accepted, run gate passed. Ratio 1.2728 / 1.2692, inside [1.07, 1.37]. S_eq(0.50) 0.9564 / 0.9563, **misses** ≥ 0.98. 756 / 926 s | W4b-3e A1: stopped by the disk guard at 0.685 d of 1.1 d, with 169 flagged chunks (168 of them capture-limited), 13,816 s. No ratio |
| C3 | W4b-1h, the scoped baseline: 149.744 / 149.790 / 149.904 L at L1 / L2 / L4, inside T′ | No run |

So where the sidecar accepted unconverged chunks it finished and came close on C1's recharge. What arm B can show on C1 is
**robustness at no loss of accuracy**: the same answer with no accepted unconverged step. It cannot show an accuracy gain there.
On C2 the October miss of S_eq is attributed, as a hypothesis, to the network's storage law on a sloping chain, which arm B keeps.

### 4.2 What arm B must keep, and the list of differences

"The coupling was the cause" can be concluded only if arm B keeps arm A's closures and host discretization.

- **Kept as they are:** `geometry.Segment` (`h_of_V_ext`, wetted area), `graph.Network` link flows with the junction rule "cap",
  the outlets, `exchange.vg.VanGenuchten`, the residual and Jacobian of `exchange.radial.RadialRichards` as blocks of the global
  system, M26's S_eff, the kernel's averaging and distribution weights (`sidecar/kernel.py`, `_far_psi`), and the overlap of the
  radial annulus with the host cells.
- **Not ported:** the coupling-only machinery (M47, M49, M50, M51, the feedback iteration, M25 chunking, the capture tolerance).
- **Necessarily changed, each to be fixed in writing before the first coupled run:** (1) the full/empty and dry limits of the
  network store, as complementarity conditions (semi-smooth Newton or an active set), not a penalty; (2) the wall condition's
  switches (head, seepage, no-flow; the wet fraction at V = 0), with any smoothing width stated; (3) the sump capture, which
  becomes an instantaneous law between the pond and the segment; (4) the far field and kernel, now implicit.
- The executing session writes these in `prototype/monolithic/DIFFERENCES.md` and commits it before the first coupled run.
  The reviewer reads it at the day-5 review. A difference found later that is not on the list voids the attribution for the
  runs it touched.
- The radial sub-models are not replaced by a cheaper exchange law.

## 5. Measures (frozen now)

For each arm that runs, on each case:

1. Completes the event with no accepted unconverged step (yes or no).
2. Error on the registered observable against the reference.
3. Wall time for the event, and the machine and core count.
4. The same observable with the time step (or its upper limit) halved: the change is reported.
5. For arm B: Newton iterations and linear solves per simulated day, and Newton iterations per accepted step inside the time
   windows of arm A's flagged chunks (A3's 39, A1's 169).
6. For arm B, where a switch is smoothed: the same observable with the smoothing width halved.

Arm B is single-process Python; arm A is ParFlow with a Python coupler. Wall time therefore compares languages as much as
formulations. Arm B's wall time is not the design tool's cost.

**Solver ladder for arm B, fixed now:** Newton with a line search; on failure the step is halved, down to a floor of 1e-7 d;
at the floor, a direct linear solve. **A stall** is a step that fails with the ladder exhausted. A stall is a result, not a
tooling failure.

## 6. Checkpoints and stop rules for arm B

- **Day 5 (2026-12-19):** the prototype host, without features, reproduces ParFlow's featureless run on the same box,
  grid and construction at DX 0.25 m. The tolerance is B0a's: the cumulative edge runoff (`lane_all`) and the soil storage change within
  0.5 % of the cumulative rain at every archived time, and books ≤ 0.5 % (W4b prereg, `2026-09-28-W4b-coupled-ladder-prereg.md`, line 183; W4b record line 18 and §2).
  If D5a or D5b fails, B stops and that is the result. This guards against the overruns of June and July.
  - **D5a:** RC box, clay, ψ_i −150 m, to 0.437 d: `~/parflow-runs/w4b3e/A3_ctl/control.npz`
    (1b058f6732e99f23554d7aac608b0a27e8ab78491e10d509599051d0e47a4a09). This is C1's host: dry-clay wetting and ponding onset.
  - **D5b:** RC box, loam, ψ_i −150 m, to 0.9 d: `~/parflow-runs/w4b3e/A2_ctl/control.npz`
    (8edad1eb6dac031680a62423a6c3aab123537ba7d3d1638112557dd62f0336a1).
  - **Before C3 and C2, not a day-5 condition** (the pad boxes use ParFlow's terrain-following grid; the RC box does not):
    the loam pad to 0.9 d, `~/parflow-runs/w4b1h/D_m26_L4_ctl/control.npz`
    (b2361e129ab8719ce2bfb5346e40aa44ab3bf03dcf67c51c2a10da0b699ef5fa; `w4b1h` is not yet on the never-clean list), and the
    clay pad to 0.685 d, `~/parflow-runs/w4b3e/A1_ctl/control.npz`
    (5e7b24f7ff2cc926d1519fb013e3d7b8ea7bdc5c25b8fc61e7997d0b2867344f).
  - The controls are W4b's matched featureless controls: the coupled host with `sumps=False, liner=True`
    (`w4b_ladder.pair`), run as chunked restarts.
  - **Why not G0 [E].** G0's tolerance is a self-convergence bar on another domain. It needs three vertical rungs with
    monotone increments, |A3 − A2| ≤ 1 pp of the runoff fraction, and books ≤ 1 %, on the 26 × 40 m tilted-V hillslope
    (plan §5 lines 287–299; G0 record §1). It is not an agreement bar between two codes, and G0 has no run on the 3 × 4 m
    box. On the pad box, 1 pp of the runoff fraction is about 43 L, seven times C3's ± 6.2 L band. The check above uses the
    same grid and the same soil laws, so a difference can only come from the new host's own numerics. Of the two box types,
    the dry-clay RC box is the hard case. The pad boxes shed water by saturation excess from a shallow water table, and
    there B0b found the partition insensitive to the grid (+0.07 %; W4b record §3).
  - A miss of the 0.5 % bar is reported with the step-halving measure. The bar is not relaxed.
- **Day 10 (2026-12-28):** C1, then C3, then C2. C1 comes first because it needs no terrain-following grid and is where arm A
  stops on flags. Whatever has run by then is reported; the time box is not extended without Arik's decision.
- **Expected reach.** The executing session's estimate for all three cases is 14 to 15 working days. In 10 it expects the day-5
  check and C1, and C3 only if the terrain-following grid goes fast. C2 is not expected.
- **Cut first, in this order:** C2; the represented FO run for C1's sign clause (then R_RC is read against 2.7702 m³ only and
  R_RC > R_FO is "not read"); the halving measures on cases other than C1.
- A failure of the prototype's own code is a tooling failure: fix, one log line, rerun. It is not a result.
- No mechanism is added to make a case pass. If a closure from `pids_network` is changed, the change is listed with its reason.

### 6.1 Addendum, 2026-12-15 (reviewer; fixed before any arm B run)

- **D5a's reach.** The clay control `w4b3e/A3_ctl` ends at 0.437 d because a control runs over its coupled run's chunk
  times and that run stopped there (executing session's reading of `w4b_ladder.pair`). So day 5 tests the clay host only
  during rain. D5a stays the gate as registered.
- **Informative row, not a gate:** the October clay control `w4b2/V4_rc_clay_dry_L1_ctl` reaches 0.9 d, but at host
  tolerance 1e-6 its own books miss by -0.63 % of rain (executing session's reading), more than the 0.5 % bar. The D5
  record shows the prototype against it with that miss beside each number.
- **Before C1 is read:** the clay host must also be checked after rain ends (0.6 to 0.9 d), either against a
  tight-tolerance featureless ParFlow control to 0.9 d at the same 0.5 % bar, or by a stated argument the reviewer accepts.
  A new control is a ParFlow run and needs the reviewer's accept with its estimated wall time.
- **Done 2026-12-15, accepted by the reviewer:** `~/parflow-runs/armB/clay_ctl_09/ctl/control.npz` (sha256 `11970c89…ae337d`,
  record `validation/sanity/armB_clay_ctl_09__2026-12-15.md`) is the clay reference for 0 to 0.9 d, at the 0.5 % bar. The
  reviewer recomputed from its archived rows: at 0.9 d runoff 1.99402 m³ and soil gain 1.60608 m³ of 3.6 m³ rain; against
  `A3_ctl` at most 0.014 % of rain apart over 0 to 0.437 d. Its books: +0.1316 % of rain in the first chunk on the ledger
  term that leaves out specific storage, at most -0.016 % with it. The reviewer's 0.1 % condition is read on the complete
  balance and is met; this reading was fixed after seeing the number, and is recorded as such. The informative row uses
  this control. The October control is dropped: it differs from this one by up to 0.70 % in runoff and 2.08 % in storage
  (executing session's figures, not recomputed).
- **Like with like:** the prototype's soil gain is compared with the control's `dS`, or with `dS + dS_ss` if the prototype
  carries specific storage. The D5 record says which.
- **Step rule for D5:** per control chunk, step limit chunk/32, growth x1.3, halving on failure to the 1e-7 d floor;
  the halving measure uses chunk/64. Linear solves are direct on every Newton step, so the ladder's third rung is always
  on and is not counted as an escalation. The step rule for coupled runs is stated separately before C1.
- **Kept until the final record:** `~/parflow-runs/w4b2`, `w4b1h`, `w4b3e`, `w4b3f_a3`. Nothing in them is deleted.

### 6.2 Amendment, 2026-12-15: one redo rung with a max-norm line search (made after a stall)

**What happened.** On the registered ladder the featureless clay host (D5c, not a day-5 gate) stalled at 0.600481 d, just
after rain ends, at both step caps. The two gates D5a and D5b passed (executing session's figures; the reviewer checks them
from the D5 record). The stall on the registered ladder stays a result and is shown in the final record.

**Why the ladder is changed.** Arm A's host does not pass this moment at 1e-9 either. In `clay_ctl_09` the first half of
chunk 173 (from 0.6 d) failed twice and completed on the host ladder's rung "tol 1e-5", that is 1e-8, with 63 steps,
2,073 Newton iterations and 12 failures; the second half at 1e-9 took 33 iterations (reviewer's reading of `piece_rows`).
The registered ladder held arm B's host to a tolerance arm A's host is not held to.

**Decision.** Arik, 2026-12-15, in the executing session, as that session reports it: first "Add a ×10 tolerance rung";
then, after the norm test below, "Max-norm search at 1e-9". The second replaces the first.

**The norm test (executing session's diagnostics from `clay_ctl_09`'s state at 0.6 d; not gated runs).** As registered
(2-norm line search, 1e-9): stall. Max-norm Armijo line search at 1e-9: passes the rain-off interval with 904 steps,
10,554 Newton iterations, 329 failures. 2-norm at 1e-8: passes with 374 steps, 2,095 iterations, 128 failures. So the stall
on the registered ladder was partly the prototype solver's (a 2-norm line search against a max-norm stop), not the
discretization alone. The discretization is hard there for both codes.

**The rung, and its conditions (fixed before any coupled run):**

1. An interval that stalls is redone from its start with a max-norm Armijo line search, at the registered tolerance
   1e-9 m³. One rung only. The setting is not carried into the next interval. A stall on the redo is a stall. The
   tolerance is not relaxed anywhere.
2. Each use is logged with its interval, steps, Newton iterations and failures, and its contribution to the books.
3. In the C1 decision rule (§7): a use inside arm A's flagged windows (0.30 to 0.437 d) counts as not clean there. A use at
   rain-off is reported and does not count against clean.
4. D5c is rerun with the rung and must meet the 0.5 % bar at every time before C1.
5. D5a and D5b stand only if the rung is never used in them; a test shows the march is unchanged when no stall occurs.
6. Before the first coupled run, the coupled step rule states the stop norm, the line-search norm and the scaling of
   the blocks (host cells, network stores, wall sub-model nodes).

**Not adopted:** the ×10 tolerance rung (it relaxes accuracy where a solver change does not); smoothing the pond kink or the retention curve. It changes the discretization against ParFlow and would
void D5a and D5b.

**Steps below the floor.** An accepted step below 1e-7 d that only lands on an archived time is not a step "below the floor"
in §7's sense; the D5 record shows from the step log that every such step is a landing. For coupled runs the step before
is stretched to land instead, stated in the coupled step rule before C1.

### 6.3 C1, first runs, 2026-12-15: a stall, and what was fixed before any observable was read

**Order kept.** A Codex read of `DIFFERENCES.md` part B (reviewer, read-only) found differences from arm A that the list
did not declare as they are, and one meter bug. The executing session corrected the list and the README in `a0e9261`,
after the three C1 runs had ended and before any C1 observable was opened (its statement; watchers showing R were stopped).

**Result.** The C1 gate run stalled at 0.241177 d; the half-step run at 0.241170 d; the run with the ramp halved at
0.241201 d. The §6.2 redo stalled at the same point. This is before arm A's flagged windows, so by §7 it reads "stalls
elsewhere: no conclusion on the coupling". It stays a result. No R at t_end exists from these runs.

**Cause, as the executing session diagnosed it from the logs and one traced replay (not checked by the reviewer yet).**
All failures are line-search failures; none is a singular factor. At the stall the drywell has just filled. Arm A's law
for a full drywell (deviation 2, `coupler.py` 641 to 645) sets its head to max(h_19, top). Here that is a jump of 13 cm
at the instant V_20 reaches V_max, so the drywell's balance row is discontinuous and has no root. Part B listed this
item (B9) as "kept", with the jump noted. Registration §4.2 (2) required every wall-condition switch to be treated at
the new state with a stated smoothing width; this one was missed.

**Fixed now, before any C1 observable is read:**

1. **Sensitivities bound the attribution.** If either sensitivity run (drywell ramp halved; arm A's capped sharing of
   the drywell's shortfall) moves R by more than 0.067 m³ against the gate run, C1 is read in §7's second row at best.
2. **B9 is smoothed with the one stated width.** A full drywell's extra head, max(h_19 - top, 0), is blended in linearly
   over the last 0.0625 m of the drywell's depth (the top slice; the same width as the slice ramp, B8). Arm A's law is
   the limit of zero width. Measure 6 halves both together (0.03125 m). This is a change made after a stall; the stall
   above stays in the record beside it.
3. **Not adopted for the comparison:** a confined-store law (the full drywell's head as an unknown set by inflow equal
   to wall outflow). It is the more physical closure and is noted for whatever route follows, but it is not arm A's
   closure and would remove the attribution.
4. A stall of the rerun is a stall. No further closure change is made on C1 inside this comparison without a new entry
   here first.

### 6.4 C1, reruns with the B9 blend, 2026-12-15 to 16: all stalled; what is read and what is fixed next

Written by the reviewer on 2026-12-16 when no run was going. The counts are the reviewer's reading of the four result
files under `~/parflow-runs/armB/c1b*` (code `733c307`). Arik's words on continuing after the first stall, as the
executing session reported them: "Build the blend and rerun (Recommended)".

| Run | Stalled at [d] | R at 0.6 d [m³] | Redo uses | Failed attempts | Failure rate 0.30–0.42 / 0.42–0.437 d | Worst books [m³] | Wall [s], parallel |
|---|---|---|---|---|---|---|---|
| Gate (cap/32, widths 0.0625 m) | 0.614946 | 2.69738 | 12 | 14,372 | 33.7 % / 29.0 % | 4.3e-5 | 64,344 |
| cap/64 | 0.614943 | 2.69746 | 7 | 13,570 | 25.0 % / 16.5 % | 1.05e-4 | 76,246 |
| Widths halved (0.03125 m) | 0.614945 | 2.69727 | 12 | 15,137 | 36.7 % / 28.9 %; one redo inside the first window | 2.4e-5 | 77,906 |
| Arm A's capped sharing (B7) | 0.096869 | none | 1 | 91 | not reached | 8.5e-7 | 477 |

The median Newton count per accepted step is 2 in both windows in the three long runs. The last archived time is 0.6 d
in each; R at 0.9 d does not exist.

**Reading under §7.**

1. No run completed. The three long runs stall in the first interval after the rain ends, outside arm A's flagged
   windows: §7's fourth row, "stalls elsewhere: no conclusion on the coupling". The solver-effort test fails in both
   windows in all three (limits 2 % and 9.3 %). C1 is not clean on either count.
2. The partial answer is settled numerically: R(0.6 d) moves by 8e-5 m³ with the step cap halved and by 1.2e-4 m³ with
   the widths halved. It has no reference at 0.6 d and is not an accuracy result.
3. The prototype passed arm A's G4 stop point (0.437 d) with no redo in the gate and cap/64 runs. That is reported as
   an observation. It is not "clean" (item 1).
4. **The capped-sharing sensitivity stalled and gives no R.** A stalled sensitivity does not bound the B7 difference.
   The attribution is open on B7; had a run completed, C1 would have read no higher than the second row on this ground.
   Arik's words to the reviewer on smoothing that rule now or waiting for a traced replay and the drywell-wall volume:
   "Proceed as recommended" (wait).
   **Correction, 2026-12-16, after the entry above was committed (`0fedab1`).** The executing session's replay of the
   saved stall state shows this stall is a bug in the prototype's own `dw_cut` "cap" mode, not a property of arm A's
   rule: the cap's ordering took an unwetted slice (a = 0) with the largest positive head flux, the active set's weight
   was zero, and the Jacobian got a division by zero (NaN in J, F finite; `pmono/contacts.py` 135; its report, not
   checked by the reviewer). By §6 that is a tooling failure, not a result. The row above stays as what happened; it
   carries no reading about arm A's sharing rule. B7 is still unbounded until a corrected sensitivity has run; that
   rerun needs Arik's word under "Fixed now" item 1.
5. **Diagnosis so far (executing session's replays; the reviewer read `coupler.py` 978 to 987 and confirms the rule).**
   The final failed step sits on arm A's dry-column closure: the dry model is closed where the band's dry thickness U
   is zero and gets a Dirichlet far face, not scaled by U, as soon as U > 0. Segment 19 was falling through that level
   (V/V_max 0.5793) at the stall. This is a third closure switch that §4.2 (2) required to be smoothed and that part B
   listed as kept (B8). It explains the last step only. The crawl at 0.451 to 0.48 d and about 10,700 failures after
   0.437 d with the largest residual in soil cells are **not attributed**: no channel crosses that level then, the
   featureless host (D5c) crosses the same stretch with one failure, and no state was saved there (the run script wrote
   its record only at the end).
6. **Deviation by the reviewer.** At 00:10 on 2026-12-16 the reviewer projected days to weeks from two intervals and
   recommended stopping the runs. The runs sped up after 0.48 d; the recommendation was withdrawn at 08:00. Nothing was
   stopped.

**Fixed now, before the baseline and before any further prototype run:**

1. No closure of the prototype is changed and no C1 run is started without a new entry here and Arik's word.
2. The run script gets a periodic record with a restartable state at each archived time before any further run.
3. **Arm A baseline (Arik to the reviewer, 2026-12-16: "Proceed as recommended").** The frozen coupler, unedited, on
   C1 with `w4b3e.flag_kw(8, "rc_clay_dry")` and on C2 with `w4b3e.flag_kw(32, "v8_open")`: flagged chunks are accepted
   (`on_limit` "flag") and the one change is `stop_flagged=None`. Kept: the power gate, the disk guard, and a soft wall
   cap of 3 h per run at chunk ends (the reviewer's choice, to stay inside the approved 6 h; a capped run is a partial
   result). Launched from the reviewer's scratchpad into `~/parflow-runs/armA_baseline`; no tracked file is edited
   while it runs. Read from it: completion, the flagged chunks and their times, R at 0.9 d against 2.7702 m³ and the
   host books on C1 with the featureless control `clay_ctl_09`; the storm ratio and S_eq(0.50) on C2; R, capture,
   exchange and network storage at 0.6 d on C1 beside the prototype's; wall time. It is a baseline for the comparison
   record, not a new gate on arm A: no pass mark is set here.

### 6.5 Arm B closed at C1, 2026-12-17; what the remaining time goes to

Written by the reviewer with nothing running. The reviewer asked Arik on 2026-12-16 whether to close the prototype arm
at C1 on three recommendations and move the remaining time to the ATS run and the frozen coupler's network rules.
Arik to the reviewer, 2026-12-17: "Yes, proceed as suggested".

1. **Arm B stops here.** C1's record is `validation/sanity/armB_C1__2026-12-16.md` (`6a81ce4`): seven runs, seven
   stalls, §7's fourth row. No C2 or C3 run in arm B. The code and archives stay as they are.
2. **The corrected capped-sharing sensitivity is not run.** B7 therefore stays unbounded. This costs nothing in the
   reading, because no run completed and no attribution to the coupling is claimed.
3. **No remedy for the dry-column switch (B8) is built.** It explains the last step of each stall only; the soil-cell
   failures and the crawl at 0.451 to 0.48 d stay unexplained and are recorded as such.
4. **Arm C gets a run** (§4 made an install a separate decision; this is it). ATS from its published container image,
   C3 with the trench meshed, as `docs/strategy/2026-12-14-arm-C-ATS-documentation-check.md` §3 proposes. Reviewer.
   The observable, the mesh and the measures are fixed in an addendum here before the first run that is read.
5. **Arm A's network rules are read, not changed.** §2's freeze stands: no edit to the sidecar line. From the existing
   archives (`~/parflow-runs/armA_baseline`, `w4b3e`, the October runs) the executing session traces where C1's +2.6 %
   in R and C2's S_eq(0.50) of 0.956 against 0.98 come from, and tests its hypothesis on the spill rule (the pond at
   the start of a sub-step; 5 L between the two configurations). Any run it needs is proposed to the reviewer first.

### 6.6 Arm C run: ATS on C3 with the trench meshed (fixed 2026-12-17, before any run that is read)

Written by the reviewer with nothing running. Authority: §6.5 item 4.

**Code.** ATS 1.6.0 (`metsi/ats@sha256:aa4894fa...52e222`, arm64) in a container (colima, 8 cores, 10 GB) on the M5
laptop. Input generator `prototype/ats_c3/make_case.py` (sha256 a2f2913f...996a49), which edits ATS's own
`04_integrated_hydro/hillslope_inf.xml` and builds the mesh with ATS's `meshing_ats.py`. Runs in `~/parflow-runs/armC`.

**Construction.** Box 3 m x 4.8 m, 1 m of soil below the surface everywhere, 48 x 24 x 16 hexahedra (0.0625 x 0.2 x
0.0625 m, the reference's grid). Soils, Manning n, specific storage, rain (0.5 m/d to 0.6 d, end 0.9 d) and the
initial water table (0.35 m above the base, parallel to the surface) are the reference deck's, converted to SI.
Trench: cells with centre in x [1.35, 1.65], y [0, 4.2], full depth (the deck's centre-in-box rule: 4 columns, 21
rows). All subsurface faces closed. Surface outlet: zero-gradient outflow along the whole edge y = 4.8.

**Declared differences from the reference (ParFlow, `bp0_loam_*`).**
1. The surface is a real one: z_s = 1 + 0.05 |x − 1.5| − 0.02 min(y, 4.2) − 0.10 max(y − 4.2, 0). ParFlow's slope
   strips (diversion, kinematic berm, gap) are not the gradient of any surface and cannot be meshed. So there is no
   diversion and no gap lane: the stream runs over the trench to y = 4.2 and leaves in the valley line.
2. Overland flow is ATS's diffusion wave, not ParFlow's kinematic wave.
3. The mesh follows the surface (deformed hexahedra); ParFlow's terrain-following grid is a different approximation.
4. ATS's discretisation (mimetic finite differences below ground, finite volumes on the surface, upwinded relative
   permeability) and water properties (997 kg/m3, 8.9e-4 Pa s) replace ParFlow's.

**Observable.** With no gap lane, the comparable reference figure is the all-lanes one: base minus feature
cumulative edge outflow at 0.9 d, **141.93 L** (`W4b1g_Tdense.json`, `all_lanes_reduction`; the gap-lane T′ is 148.96
L). Reporting mark: 141.93 ± 6.1 L (T′'s half-width), that is [135.8, 148.1] L. It is a reporting mark, not a pass:
differences 1 and 2 can move it. Also reported: each run's outflow against the reference's 3,546.3 L (base) and
3,404.4 L (feature).

**Gates on each run (tooling, not results).** Initial soil water within 0.1 % of the reference's (5.4132 m3 base,
5.2599 m3 feature). Books: rain − storage change − outflow within 0.1 % of the rain (4.32 m3).

**Solver, fixed.** ATS's coupled-water solve, `nka_bt_ats`, nonlinear tolerance 1e-6, GMRES with block ILU, step
control by iteration count ("smarter"), largest step 600 s, 4 processes per run.

**Measures (§5).** (1) Completes, with the count of failed steps. (2) The observable. (3) Wall time; the bar is the
reference's own cost, about 70 s per ParFlow run on one process (`deck_wall_s`). (4) The pair again with the largest
step 300 s, and again with the nonlinear tolerance 1e-7 (the steps are set by the iteration count, so the tolerance
is the sharper test). (5) Reported, not read against the mark: the pair on a mesh graded in x (0.0625 m at the
trench growing to 0.3125 m; 20 x 24 x 16 cells), as a first look at what local refinement buys.

**Seen before this entry (smoke runs, feature mesh only).** One run with the unedited solver settings, stopped at
0.048 d; three trials to 0.06 d (block ILU, BoomerAMG, block ILU on 4 processes: 201 s, not finished in 270 s, 129
s). Initial soil water 5.25993 m3. Edge outflow to 0.048 d was 5.9 L. No base run and no observable existed.

## 7. Decision rule

The reviewer writes one record with the table of measures and a recommendation; Arik chooses the route.

The rule reads on C1. C3 and C2 add to it if they run.

"Clean" means: the event completes with no stall and no accepted unconverged step; no step goes below the floor (§6.2 on
landing steps); and the solver-effort test below is met inside the windows of arm A's flagged chunks.

**Solver-effort test (amended 2026-12-15, before any coupled run).** The first wording compared the flagged windows with
the run's own median. That assumed the featureless host is easy there. It is not after 0.42 d: ParFlow's featureless clay
controls have no failed native step before 0.42 d and 3 (`A3_ctl`) or 10 (`clay_ctl_09`) in 0.42 to 0.44 d (reviewer's
reading of `piece_rows`), and the featureless prototype has 12 failed attempts at 0.4232 to 0.4325 d. The executing session
traces this to the second soil layer saturating under the pond from about 0.385 d (its reading of `A3_ctl`'s pressure
files; in the D5 record). So the test is read against the featureless prototype in the same window (D5a, cap/32,
`~/parflow-runs/armB/r2/d5a/D5A.npz`, executing session's counts; the reviewer checks them with the D5 record):

| Window | Featureless: accepted steps | median Newton per accepted step | failed attempts |
|---|---|---|---|
| 0.30 to 0.42 d | 2,774 | 1 | 0 |
| 0.42 to 0.437 d | 495 | 1 | 12 (2.4 % of accepted steps) |

C1 meets the test if, in each window: the median Newton count per accepted step is at most 2; failed attempts are at
most 2 % of accepted steps in the first window and at most 4.8 % (twice the featureless rate) in the second; and the
redo rung of §6.2 is not used. The two percentages are the reviewer's choice, fixed here in advance; they have no other
basis. The counts themselves are reported whatever the outcome.

**Correction, 2026-12-15, after C1 was launched and before any C1 result existed or was read.** The table above is the
wrong reference for C1. D5a runs on `A3_ctl`'s chunk times, which the coupled run had shortened; C1 runs on
`clay_ctl_09`'s uniform chunks, as D5c does. In the same windows D5c (`r3/d5c/D5C.npz`, with the redo rung, which was not
used before 0.6 d) has, by the reviewer's own count from the step and failure logs:

| Window | Featureless D5c: accepted steps | median Newton per accepted step | failed attempts |
|---|---|---|---|
| 0.30 to 0.42 d | 1,106 | 1 | 0 |
| 0.42 to 0.437 d | 172 | 1 | 8 (4.7 % of accepted steps) |

The rule is unchanged ("twice the featureless rate at the same step lengths"), so the second window's limit is 9.3 %,
not 4.8 %. The first window's 2 % and the median limit of 2 stand. The reviewer confirmed D5a's counts as well (2,774
and 495 steps, 0 and 12 failures).

**Caution fixed with it:** the host difficulty after 0.42 d is not evidence about arm A's flags. They begin at 0.30 d,
before any second-layer cell saturates.

**Accuracy mark on C1:** |R_B − 2.7702| ≤ 0.067 m³ + |R_B − R_B(dt/2)|. The 0.067 m³ is the October coupler's own error on this
case (§4.1). The question it asks: is arm B at least as accurate as the sidecar where the sidecar finished? It is a reporting
mark, not a V4 pass. (Revision 2 used 20 %, from plan line 412. That was too loose: 20 % of R is 62 % of the reference's
RC − FO contrast of 0.897 m³.)

| Outcome on C1 | Reading | Recommendation |
|---|---|---|
| Clean, and R inside the mark | One implicit system gives the sidecar's answer without accepting unconverged steps. The slow convergence belonged to the partitioned coupling | The monolithic route; the host question (own solver or ATS) is settled separately |
| Clean, but R outside the mark | B is robust, but less accurate than the sidecar. The robustness may come from its changed closures (§4.2) | Read the differences one at a time before choosing |
| Stalls inside arm A's flagged windows | The cause is in the closures or their switching, not the coupling | Work on the closures before any change of host |
| Stalls elsewhere | A new difficulty of the prototype | Reported; no conclusion on the coupling |
| Day-5 check not reached or failed | No evidence either way | ATS or a meshed feature on their own merits |

If C3 runs, its arrest against T′ is the accuracy anchor: a clean C1 with C3 outside T′ is read as the second row.
If C2 runs, S_eq(0.50) is read against 0.98 and against the October 0.956. A clean run that lands near 0.956 repeats a
closure result: "closure, not coupling". It does not count against the monolithic route.
If C1 and C2 both run and disagree on "clean", each is reported in its own row and the recommendation follows the worse one.

**A question this comparison does not settle:** whether the October coupler's accepted flagged chunks were harmless. Its C1
answer was within 2.4 % with four of them. The G4 stop-on-flags rule was adopted later; the stop rules of the strategic review §5
are read with this in mind.

A run-time budget per storm and site for the design tool is still open (Arik). Until it is set, wall times are reported without a pass mark.

## 8. Reviews

One review of this page before any code (reviewer, once **[E]** is filled). One review of the day-5 checkpoint. One review of
the final record, with an independent Codex read. Gates: the prototype's own tests plus a smoke run; the full suite is not run,
because no existing code changes.
