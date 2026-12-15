# Registration: architecture comparison (2026-12-14 to 2026-12-28)

**Status:** DRAFT by the reviewer session. It becomes binding when the executing session has filled the items marked **[E]**
and the reviewer has accepted them. **Decision behind it:** Arik, 2026-12-14, option A of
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
| A | Current sidecar at G4. No new runs; numbers taken from the W4b-3e and W4b-3f records | reviewer | 0 |
| B | Monolithic prototype: network storage and exchange unknowns in one Newton system with a finite-volume Richards host and a surface-ponding unknown. Sparse matrices, Python, reusing the `pids_network` closures. New directory `prototype/monolithic/`; nothing existing is edited | executing session | 10 working days |
| C | ATS: capability check from its documentation only (unstructured mesh, local refinement, one surface-subsurface solve, internal sources or embedded features). An install is a separate decision after the check | reviewer | 2 days |
| D | Upscaled dense network, paper study: what a unit-cell solution would have to supply, and which existing reference runs could test it | reviewer, with a Codex read | 3 days |

Who does what is the reviewer's default and Arik may change it.

## 5. Measures (frozen now)

For each arm that runs, on each case:

1. Completes the event with no accepted unconverged step (yes or no).
2. Error on the registered observable against the reference.
3. Wall time for the event, and the machine and core count.
4. The same observable with the time step (or its upper limit) halved: the change is reported.
5. For arm B at the intervals where arm A flagged: Newton iterations per step.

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
- **Day 10 (2026-12-28):** C3, then C1, then C2. Whatever has run by then is reported; the time box is not extended
  without Arik's decision.
- A failure of the prototype's own code is a tooling failure: fix, one log line, rerun. It is not a result.
- No mechanism is added to make a case pass. If a closure from `pids_network` is changed, the change is listed with its reason.

## 7. Decision rule

The reviewer writes one record with the table of measures and a recommendation; Arik chooses the route.

- B completes C1 and C2 with no accepted unconverged step and Newton counts do not grow at arm A's flagged intervals:
  the partitioned coupling was the cause. Recommend the monolithic route, with the host question (own solver or ATS) settled by C.
- B stalls at the same intervals: the cause is in the physics closures or the switching, not the coupling. Recommend work on the
  closures before any change of host.
- B does not reach the day-5 checkpoint: no evidence either way; recommend C or D on their own merits.

A run-time budget per storm and site for the design tool is still open (Arik). Until it is set, wall times are reported without a pass mark.

## 8. Reviews

One review of this page before any code (reviewer, once **[E]** is filled). One review of the day-5 checkpoint. One review of
the final record, with an independent Codex read. Gates: the prototype's own tests plus a smoke run; the full suite is not run,
because no existing code changes.
