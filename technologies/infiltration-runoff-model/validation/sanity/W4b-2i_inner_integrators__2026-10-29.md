# W4b-2i — the inner time integrators at a fixed schedule, and the host tolerance on the fine schedule (2026-10-29)

**Prereg:** `docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md` (`ee4c4e4`), amended before the build on Codex's prereg
review (§9, `854cba4`; integration record `validation/sanity/W4b-2i_prereg_review_integration__2026-10-29.md`). §8 deviations 1
(`05b4b29`) and 2 (`c7cf807`), each logged before its launch.

**Build:** tests `a15184e` (U1–U16, all failing before the code), code `650e483` (M40, M41′, M42, `parflow/cases/w4b2i.py`).

**Archive:** `~/parflow-runs/w4b2i/`: `W4b2i_B.json`, `W4b2i_Wpp.json`, `W4b2i_{R,N,Q,H2}.json`, `W4b2i_M_{R,N,Q,H2}.json` (+
`M_<arm>_meter.npz`), `W4b2i_E.json`, `W4b2i_gates.json`, the run directories. Read only: `~/parflow-runs/w4b2v/` (the bases W′ and
S2, `W4b2v_E.json`) and W4b-2v's own read-only sources. Every number below is read from these files.

**Review.** Codex's review (2026-10-30, `W4b-2i_critical_review__2026-10-30.md`, untracked) is integrated in §9, with an
archive-only supplement (`W4b2i_review.json`, `--stage review`), tests U17–U23 first, and four code corrections (W″'s complete
gate, `n_cap_att`, each arm's M40 check, the meter's power gate). Corrections are marked in place ("Review 2026-10-30"), and
the original wording is kept. No reading, category or prediction changed.

Units: τ is W4b-2q's comparison tolerance; b = τ/9 per OBS item, τ/3 per event; 1 mL = 1e-6 m³.

## 0. The reading

| part | reading |
|---|---|
| the identity (W″) | **passes** |
| the sub-models' cap (R) | **within budget** |
| the host's step cap (N) | **within budget** |
| the network integrator (Q) | **within budget** |
| the fine-schedule host tolerance (H2) | **within budget** |

All 14 predictions hit (§6). No item or event is unread, flagged or outside its closure budget on any arm.

**What this establishes (§9-6's wording).** The tested perturbations are individually within the declared budgets on K_fo's
schedule:
- halving the sub-models' step cap at fixed coupling boundaries (R);
- capping the host's native step at chunk/8 (N);
- doubling the network's backward-Euler substeps (Q).

The remaining schedule sensitivity is not isolated among coupling updates, restarts, boundary truncation and interactions. On
S2's schedule, tightening the host tolerance to ×0.001 (H2) moves no decision quantity by more than 0.017 τ. That is low
sensitivity to this tightening, on this schedule and this window. It is not evidence that ×0.001 has converged.

**What it does not establish.**
- It does not certify W′'s inner settings for a coupling-only comparison. The three changes were made one at a time, so their
  interactions are untested.
- Each arm is one twofold step past its base, not a convergence study.
  - *Review 2026-10-30:* false as worded. R and Q double one nominal resolution, N applies the chunk/8 cap, and H2 tightens
    the tolerance tenfold. Each arm tests one finite perturbation of its base; none is a convergence study.
- The event timing that W′'s own output grid cannot resolve stays unresolved: 15 paired brackets on R, N and Q (§3.3).
- No physical construction, physics claim or adoption follows.

## 1. Conduct

- **The power** (`pmset -g batt`, read by the driver before each launch and recorded in each stage JSON):
  - B started on battery (56 %) under §8 deviation 1, on Arik's "please proceed now; I'll plug in the computer shortly", and
    ended on battery.
  - W″ started on battery (36 %) under deviation 2 and ended on AC.
  - R, N, Q and H2 started and ended on AC (43 %, charging). Each deviation was committed before its launch.
    - *Review 2026-10-30:* 43 % is the launch reading. At the end, all on AC: R 67 %, N 57 %, Q 57 %, H2 77 %. These are
      snapshots at launch and end, not continuous monitoring.
- **Two test errors of mine**, fixed after the tests-first commit and before B, disclosed in `650e483`:
  - U11 passed the window name "fo" as the chain kind (it is "rc_fo").
  - U12's WL-prepass case expected a booked contact march. The T5 setup accepts nothing, so every wet model is booked under the
    correction's flux wall, with the WL contact march as its proposal.
- **Before B:** read-only smoke checks on the W4b-2v archives.
  - The clock reproduces W′'s 80 of 80 step tables.
  - The acceptance wrapper equals W4b-2v's `arm_acceptance` on T.
  - `arm_items`' e equals W4b-2v's e_T on all 1,800 items.
  - `m40_reconcile` passes on W′'s 3,040 checkpoint entries.
- **Run directories:** fresh. No JSON was rewritten. Nothing was pushed.

## 2. B and W″

**B** (`W4b2i_B.json`, 2,703 s) passed on its first reading:
- U: 20 passed;
- the network suite: 680 passed, 0 failed, 2 skipped (the registered skips);
- the cases suite: 207 passed.

**W″** (`W4b2i_Wpp.json`, 670 s) is bit-identical to W4b-2v's W′ on:
- every iterate record and iterates.json's header;
- every coupled.npz series except exactly the four `m40_*` keys (the ledger's wall_s exempt);
- the same 81 checkpoints c0001–c0081;
- every native evaluation's deck and press.00001.

The rest of the run:
- M38 covers chunks 0–79 (max 1.14e-17 m³).
- The only W-C field that differs is cap_min (60 against 120 min); the post-run header is equal.
- 80 chunks, all at rung 0, no flag, no native failure, 366 accepted host steps.

**W″'s M40 record** reconciles with its own checkpoints and with W′'s, on all 3,040 (chunk, segment, model) entries. It agrees
with the archive baseline of §9-3:

| | wet | dry |
|---|---:|---:|
| booked steps | 97,546 | 97,546 |
| failures | 0 | 0 |
| booked roles | contact 1,193, flux 307, replay 20 | contact 1,520 |
| steps per march (min / median / max) | 64 / 64 / 76 | — |
| the cap binding on the contact march | 1,520 of 1,520 | 1,520 of 1,520 |

The 20 replays are the archive's 20 (chunks 30, 32 and 79). The other marches (the discarded interface evaluations) took
507,884 contact steps, 39,488 flux steps and 2,752 replay steps, with no failure.

*Review 2026-10-30:* the driver recorded this reconciliation but gated W″ on the identity alone (§9.1). W″ passes the
complete gate (`W4b2i_review.json`). The booked dry roles include 327 dry models that the correction restored and re-advanced
under their own contact wall, each with a finite proposal (§9.2).

## 3. The arms

### 3.1 Acceptance, steps and costs

Each arm reached t_b and passed A1, A2 and A4–A9. Its accepted host runs all used rung 0, with no flag, no native failure and no
accepted dump retry. M40 reconciles on every entry (12,160 on H2), and the meters pass M-I1 and M-I2 on every chunk.

| arm | chunks | accepted host steps | median host step (d) | wet / dry sub-model steps | wall (s, concurrent) | evaluations | host Newton its |
|---|---:|---:|---:|---|---:|---:|---:|
| W″ (alone) | 80 | 366 | 7.01e-4 | 97,546 / 97,546 | 670 | 271 | 3,507 |
| R | 80 | 366 | 7.01e-4 | 194,806 / 194,807 | 1,151 | 271 | 3,510 |
| N | 80 | 673 | 4.34e-4 | 97,546 / 97,546 | 745 | 271 | 5,675 |
| Q | 80 | 366 | 7.01e-4 | 97,546 / 97,546 | 734 | 271 | 3,495 |
| H2 | 320 | 1,193 | 2.23e-4 | 389,346 / 389,336 | 1,672 | 960 | 8,389 |

- **R's sub-model steps equal S1's archived counts exactly** (194,806 wet, 194,807 dry), 128 per march at the median. The radial
  cap therefore doubled the sub-model resolution as S1 did. R's host steps are W′'s.
  - *Review 2026-10-30:* equal in the cap and the counts (the review pairs S1's half-chunks with R's chunks in every one of
    the 3,040 entries), not in the march history. R does not insert S1's intermediate boundary update, and the six odd
    coarse chunks keep the registered nominal-cap discrepancy.
- **N's 80 accepted step tables equal the failure-free clock's on every chunk** (673 steps, as printed). The cap was effective
  as registered: no chunk takes a larger step than W′'s largest (§9-2). N's sub-model counts are W′'s.
- **Q's host and sub-model counts are W′'s.** Its booked wet roles differ by one march (1,192 contact, 21 replays).
- **H2's accepted host steps equal S2's 1,193.** The tighter tolerance cost Newton iterations (8,389), not steps.
  - *Review 2026-10-30:* 8,389 is over all 960 evaluations. On the accepted runs, the Newton iterations rise from 2,352 (S2)
    to 2,804 (H2).
- The walls are concurrent, so they are not comparable with the solo W″ or with W4b-2v's runs.

### 3.2 The OBS items (each arm against its own base, b = τ/9)

1,640 comparable items per arm, all "within budget".

| arm | largest e/τ (item, endpoint) | items > 0.01 τ | items > b/2 | largest on a named item |
|---|---|---:|---:|---:|
| R | 0.0005 (depth, row 18, 0.333 d) | 0 | 0 | 0.0002 τ |
| N | **0.1001** (depth, row 18, 0.167 d) | 423 | 86 | 0.1001 τ (depth at 0.167 d) |
| Q | 0.0532 (depth, row 0, 0.292 d) | 165 | 0 | 0.0199 τ |
| H2 | 0.0167 ((iv) out and (iv) net, 0.208 d) | 42 | 0 | 0.0167 τ |

- **N is within budget at 0.90 b.** Its largest items are the depth rows 12–18 at 0.167 d (0.096–0.100 τ). These are the
  items where S1 moved most (up to 2.68 τ). N moves them about 0.1 τ the other way (§4).
  - *Review 2026-10-30:* 0.90 b (0.9013) is N's value. Its slack is 0.099 b, about 10 % of the budget.
- N's 86 items above b/2 are 46 depth rows, 38 V_F rows, (iv) out and (iv) net. Its largest item that is not a depth is V_F row
  18 at 0.167 d (0.079 τ).
- Q's largest items are depth rows at 0.292 d (0.053 τ). Its largest item that is not a depth is V_F row 0 (0.042 τ).
- R's response is at the rounding level of the screen.

### 3.3 The events (b = τ/3) and the paired brackets

| arm | within budget | jointly censored | the paired brackets |
|---|---:|---:|---|
| R, N, Q | 57 | 23 | 42 within the bracket-based budget, 15 unresolved |
| H2 | 60 | 20 | 60 within the bracket-based budget |

Every both-observed detection time equals its base's (the largest e is 0 on every arm). The 15 unresolved brackets on R, N and Q
are the same 15 items that W′ compared with itself leaves unresolved (§9-5; checked item by item). They are the output grid's resolution limit, not a response
of the arms. A zero detection-time difference is not read as identical crossings.

*Review 2026-10-30:* "not a response of the arms" holds for the existence of the unresolved label. It is not a finding that
the crossing times did not respond. The 15 items go into the next decision criteria by name (§9.6).

### 3.4 H2: the residual on S2's schedule

H2 against S2, the host's residual (`resid_ss_to`, mL):

| endpoint (d) | 0.083 | 0.125 | 0.167 | 0.208 | 0.250 | 0.292 | 0.333 | 0.375 (t_b) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| S2 (×0.01) | −76.1 | −138.2 | −205.3 | −239.4 | −283.0 | −285.3 | −288.8 | −301.3 |
| H2 (×0.001) | −7.0 | −10.1 | −12.3 | −13.3 | −14.2 | −14.5 | −14.6 | −15.4 |

The residual falls about twentyfold at t_b, and no decision quantity moves by more than 0.017 τ. Both arms pass their A6 local
closure at every endpoint. The residual reduction is reported; it is not a success condition (§9-5). H2's subsurface intake is
0.335 L at t_b, S2's level (W4b-2v review: ≤ 0.34 L).

## 4. The attribution (descriptive, not causal; §3.5 as amended §9-5)

On W4b-2v's 616 S1 exceptions (`W4b2i_E.json`, `attribution`), the coverage is complete: 616 of 616 for ρ and for ρ₃.

| | median | IQR |
|---|---:|---|
| s_R | −0.0000 | [−0.0001, 0.0000] |
| s_N | −0.0253 | [−0.0369, 0.0042] |
| s_Q | 0.0009 | [−0.0000, 0.0241] |
| ρ = 1 − s_R − s_N | 1.0253 | [0.9956, 1.0370] |
| ρ₃ = ρ − s_Q | 1.0143 | [0.9968, 1.0230] |

- Signed and unclipped. R, N and Q move with S1's sign on 154, 214 and 426 of the 616 items.
- The largest |s|: R 0.0006, N 0.253, Q 0.044.
- N's largest shares are on the P rows at 0.167 d, where d_S is small (about 0.12 τ) and d_N ≈ −0.029 τ. That gives ρ = 1.253
  and 0.755 on two rows.
- On S1's largest items (the depth rows at 0.167 d, 2.65–2.68 τ; (iv) net at 0.208 d, 2.64 τ), ρ = 1.03–1.04.
- Grouped by observable and endpoint, the medians of ρ on the totals range from 0.936 to 1.075.

So R, N and Q, taken one at a time, reproduce essentially none of S1's change on these items. N moves the largest of them
slightly the other way. That is a description of three finite differences on a selected subset. It is not a decomposition of
S1's sensitivity, and it does not locate the remainder: coupling updates, restarts, boundary truncation and interactions.

*Review 2026-10-30:* "essentially none" is too broad. The typical signed responses are small (median s_R −0.00003, s_N
−0.025, s_Q 0.001), but N reaches about −25 % and +24 % on two P rows. These interventions also differ from subdividing the
schedule. Small separate responses do not exclude schedule-dependent inner effects or interactions. The signed ratios are
not fractions of error, explained variance or causal contributions.

## 5. What it feeds (each Arik's call; §9-6)

*Review 2026-10-30: replaced by §9.6.*

Every arm reads "within budget", so §9-6's first outcome applies. The options, each its own registration:
1. **A combined inner arm** (R, N and Q at once on K_fo's schedule), before W′'s inner settings are treated as adequate for a
   coupling-only comparison. Interactions are the open question this package cannot close. N's 0.90 b margin on the depth rows
   is the closest any arm came to its budget. *(Review 2026-10-30: 0.90 b is N's value; its slack is 0.099 b.)*
2. **A restart-only arm** (coarse coupling updates kept, the host's restart boundaries changed), if a coupling-specific claim is
   needed. S1 does not isolate restarts.
3. **Then the coupling-interval package** (W4b-2v record §15.5 step 4). Its fine arms can run at ×0.01 on this evidence (H2),
   with the caveat of §0. *(Review 2026-10-30: narrowed. ×0.01 is a supported candidate for S2's configuration as tested,
   not for a combined arm, a restart arm or another schedule; §9.6.)*

Unchanged: no physical construction change, no claim of better physics, no adoption. Not the ladder, W5, a placement change or a
joint tuning.

## 6. The predictions (`W4b2i_gates.json`; §3.7 as amended §9-7)

| | claim | result |
|---|---|---|
| P1 | B passes on its first reading | hit |
| P2 | W″ passes §3.2 (as amended), M38 covers chunks 0–79 within 1e-12 m³ | hit |
| P3 | R and N reach t_b, accepted, no flag | hit |
| P4 | H2 reaches t_b, accepted, no flag, no rung-2 run | hit |
| P5 | W″'s contact march has the cap binding in more than half of the 1,520 wet segment-chunks | hit (1,520 of 1,520) |
| P6 | R reads "within budget" | hit |
| P7 | N reads "within budget" | hit (at 0.90 b) |
| P8 | H2 reads "within budget" | hit |
| P9 | N's accepted step tables equal the failure-free clock's on every chunk (673) | hit |
| P10 | median ρ ≥ 0.5 on the 616 | hit (1.025) |
| P11 | every accepted arm: Ed exactly 0, F_dry nonzero on the open side of every closure and reopening, at least one of each | hit (30 / 30 on R and N, 31 / 31 on Q, 25 / 25 on H2) |
| P12 | every accepted arm: subsurface intake below 1 L at every metered endpoint | hit (max 0.101 L on R, N, Q; 0.335 L on H2) |
| P13 | Q reaches t_b, accepted, no flag, no rung-2 run | hit |
| P14 | Q reads "within budget" | hit |

- *Review 2026-10-30:* P2 was scored on the identity and M38, without M40's reconciliations (§9.1). Re-scored with the
  complete gate: hit (`W4b2i_review.json`). Fourteen hits are not fourteen independent demonstrations of accuracy.
- **P5** is an instrumentation check: the archive had already shown it (§9-3).
- **P10** is not independent evidence. Given P6 and P7, its bound already implied a median of at least 0.557 (§9-7).
- **P9** is the clock's own prediction, so a hit shows that no failure or dump retry disturbed N.
- The informative hits are P6–P8, P13 and P14, and they are screen readings, not accuracy.

## 7. Errors of mine in this package

- **The registration's three-part inventory omitted the network integrator, M41 was not a uniform refinement, and F2 understated
  the archives.** Codex's prereg review found all three, and the amendment corrected them before any build.
- **Two test errors** (§1), found when the code first ran, before B.
- **Deviations 1 and 2** (battery launches) were logged before each launch, as the amended conduct rule requires. They are
  recorded here because they depart from the AC rule; no reading depends on the power source.
- *Review 2026-10-30:* the review names more (§9.7).

## 8. Sources

- Stage JSONs and logs: `~/parflow-runs/w4b2i/` (`stage_<x>.log`, `stage_<x>.out`).
- The readers: `parflow/cases/w4b2i.py` (`same_identity`, `m40_reconcile`, `m40_summary`, `arm_items`, `attribution`, `clock`,
  `rung2_of`, `arm_acceptance`); W4b-2v's readers by import (`categorize`, `package_reading`, `events_of`, `paired_bracket`,
  `accepted_steps`, `arm_acceptance`, `arm_info`, `read_status`).
- The constructions: `network/pids_network/exchange/radial.py` (`StepLog`, `march_fields`), `network/pids_network/sidecar/coupler.py`
  (`substep_record`, `_m40_*`, `m40_arrays`), `network/pids_network/sidecar/parflow_host.py` (`max_step_frac`),
  `parflow/cases/w4b_ladder.py` (`run_coupled(substep_record=, host_max_step_frac=, network_substeps=)`, `coupler_for(substeps=)`).
- The review's supplement: `W4b2i_review.json` (`w4b2i.py --stage review`: `wpp_gate`, `m40_check`, `m40_summary`'s
  `restored_contact`, `additive_surrogate`).

## 9. Codex review integration (2026-10-30)

**The review** (`W4b-2i_critical_review__2026-10-30.md`, at `e571ead`, untracked) recommends **accept with corrections**. It
reproduced every landed reading:
- W″'s identity, its exact checkpoint set, M38 and all five M40 reconciliations;
- all 7,200 OBS records, the 320 event records, the paired brackets and the 616 attribution entries;
- M-I1 and M-I2 on all 560 metered chunks, and the 14 prediction scores.

It found no numerical discrepancy that needs a run repeated. I reproduced its archive diagnostics that this section cites
(§9.1–§9.6). I reject no finding.

**What this integration adds:**
- tests U17–U23 first (`dfe4431`), then the code (`a3546f7`): W″'s complete gate at every consumer, `n_cap_att`, the meter's
  power gate, each arm's M40 check in its A record, and the review's supplement reader;
- `w4b2i.py --stage review` → `~/parflow-runs/w4b2i/W4b2i_review.json`. It is archive only, post hoc, and gates nothing;
- `test_w4b2i.py`: 27 passed. The network suite: 689 collected, no failure reported, the two registered skip and xfail (its count line was suppressed by a doubled `-q`).

No reading, category or prediction changed. The landed JSONs are unchanged.

| review § | finding | reproduced | disposition |
|---|---|---|---|
| §1 | the driver does not enforce M40's reconciliation in W″'s gate, E or P2 | yes (`w4b2i.py:403`, `:608`, `:691` at `e571ead`) | `wpp_gate` at every consumer (U17); the landed W″ passes it; P2 re-scored: hit (§9.1) |
| §1 | the arms' M40 checks are not in their A records | yes | reported in each A record, not an acceptance condition (U22); all four pass (§9.1) |
| §2 | `n_cap_att` leaves out truncated cap-bound attempts | yes (`radial.py:77`) | fixed (U18); the landed field labelled (§9.2) |
| §2 | restored dry models keep a finite proposal with a booked contact role | yes (327, 327, 327, 328, 1,264) | the convention defined (§9.2) |
| §2 | M40 off: the numerical state is unchanged, but `run_coupled` always adds four provenance fields | yes | stated apart (§9.2) |
| §3 | the tests miss the gate, a halved chunk, a stop with the real terminal checkpoint, the solver's requested step, the acceptance wrapper itself and a truncated cap attempt | yes | U17–U22 (§9.3) |
| §4 | "each arm is one twofold step" is false; R equals S1 in cap and counts, not in march history; N's 0.90 b is its value, not its margin | yes (slack 0.0987 b) | narrowed in place (§9.4) |
| §5 | H2 does not approve ×0.01 for future fine arms in general | — | narrowed in place; the next registration (§9.6) |
| §6 | "essentially none" is too broad: N reaches about ±25 % on two P rows | yes | narrowed in place |
| §6 | "not a response of the arms" holds for the unresolved label, not for the crossing times | — | narrowed in place; the 15 items carried forward (§9.6) |
| §7 | `stage_M` records the power but does not gate on it | yes (`w4b2i.py:555`) | fixed, and `main` forwards the deviation (U19) |
| §7 | "43 %, charging" is the launch reading | yes (end: 67, 57, 57, 77 %) | corrected in place |
| §8 | the next registration must control the comparisons | — | §9.6 |

### 9.1 W″'s gate and P2 (review §1)

`wpp_gate` requires all four parts: the identity; M40 present; M40 reconciled with W″'s own checkpoints; M40 reconciled with
W′'s checkpoints. Each reconciliation must pass on exactly 3,040 entries (80 chunks × 19 segments × wet and dry). The
launches, E and P2 read only this gate. Before the fix, Codex changed both reconciliation flags to False in memory, and
`_wpp_passed` and P2 still passed. U17 now exercises eight failing records at every consumer.

**The landed W″ passes the complete gate** (`W4b2i_review.json`, `wpp_gate`): the identity, and 3,040 of 3,040 entries on
each reconciliation, with no bad entry. P1–P14 re-scored with the gate equal the landed scores.

Each arm's own reconciliation is now in its A record as `A["M40"]`. It is reported, not an acceptance condition: M40 is a
diagnostic that changes no march. All four pass: R, N and Q on 3,040 of 3,040 entries, H2 on 12,160 of 12,160.

### 9.2 M40's schema (review §2)

- **`n_cap_att`.** §9-3 defines it as the attempted steps that the cap bound, failures included. `march_fields` left out the
  truncated ones. The fix counts every attempted cap-bound step (U18; U2's assertion had encoded the defect and is
  corrected). **The landed archives' `n_cap_att`** counts the attempted cap-bound steps that were not truncated, failures
  included. The step events are not archived, so it is not recomputed. No reading used it: P5 reads `n_cap`.
- **The proposal (§9-3 corrected).** The proposal is the last march before the model's last restore, when the correction
  made that restore. It is NaN where no correction restored the model. §9-3's "NaN where the booked march is the contact
  march" fails for the dry models. The correction restores a dry model too and re-advances it under its own contact wall.
  So its booked march is a second contact march, and its proposal is the earlier one. `m40_summary` now counts these
  entries as `restored_contact`: W″ 327, R 327, N 327, Q 328, H2 1,264, all dry. P5 reads the wet models, where no entry is
  of this kind.
- **M40 off.** The numerical state, the control decisions and every archive compared in W″'s identity are unchanged. One
  output is not: `run_coupled`'s returned summary always gains the four provenance fields (`substep_record`,
  `host_max_step_frac`, `network_substeps`, `network_substeps_used`). The identity and this provenance are separate claims.

### 9.3 Tests (review §3)

Written before the code (`dfe4431`):
- **U17**: W″'s complete gate, with eight failing records, at the launches, E and P2.
- **U18**: `n_cap_att` with truncated and failed cap-bound attempts; the restored contact count.
- **U19**: the meter refuses a battery launch without a deviation, and `main` forwards the deviation.
- **U20**: M40 over halved chunks and over a stop with the real terminal checkpoint. Every logged step is booked or other
  exactly once, against a count of every `step` call.
- **U21**: the network solver is asked for chunk/20 or chunk/40 and takes that many steps.
- **U22**: the acceptance wrapper itself, behind a stub of W4b-2v's reader: the rung rule, W4b-2i's names inside, the
  names restored, and M40 in the A record.
- **U23**: the additive surrogate (§9.6).

U20 and U21 passed before the code. They cover paths that the review found correct but untested. U14's source search for
"attempts" stays, and U22 is the behavioural test that it lacked.

### 9.4 Claims narrowed in place (marked "Review 2026-10-30", the original wording kept)

- §0: "each arm is one twofold step" is false as worded.
- §1: 43 % is the launch reading.
- §2: W″'s M40 reconciliation was recorded but not gated.
- §3.1: R equals S1 in its cap and counts, not in its march history. H2's 8,389 Newton iterations are over all 960
  evaluations. On the accepted runs they rise from 2,352 (S2) to 2,804 (H2), with 1,193 steps each.
- §3.2 and §5: N's 0.90 b is its value. Its slack is 0.099 b.
- §3.3: "not a response of the arms" is about the label, not the crossings.
- §4: "essentially none" replaced.
- §5: ×0.01 narrowed to S2's tested configuration; §5 replaced by §9.6.
- §6: P2 as scored did not include M40's reconciliation.

### 9.5 Conduct (review §7)

The review finds the two battery launches disclosed and committed before each launch, and no concealed or improper
launch. The power records are snapshots at launch and at the end, not continuous monitoring. `stage_M` now refuses a
battery launch without a deviation, as the other launches do. All four landed meters started on AC. No stage directory was
moved aside, and the write-once guard held. These support the conduct claims; they are not a forensic proof.

### 9.6 Next (the review's §8; replaces §5; each Arik's call)

The order stays: a combined inner arm, then a restart diagnostic if a coupling-specific claim is needed, then a controlled
schedule comparison. Running those labels in sequence does not isolate coupling. The next registration must state:

1. **The combined arm exactly.** On K_fo: the radial fraction 1/128, the host cap rnd(ΔK/8) with the start clamp, and 40
   network substeps, against W′/W″. The host tolerance, the interface rule and the construction stay fixed. Score the full
   trajectory: all comparable items, the closures and the events, not only the 616. Report the combined signed response
   beside the sum of the three separate ones. Their difference is a finite interaction diagnostic, not a decomposition.
   - **The additive surrogate** (`W4b2i_review.json`, U23) is on the 1,640 items that all three arms read. The largest
     |d_R + d_N + d_Q| is 0.098 τ (depth, row 18, 0.167 d). The largest |d_R| + |d_N| + |d_Q| is 0.149 τ (depth, row 8,
     0.292 d). On 22 items the magnitudes sum to more than b. Neither predicts the combined arm. They show that separate
     passes give no combined guarantee.
2. **The inner settings actually used are qualified.** A combined pass against W′ is another finite sensitivity result,
   not convergence. Register any further refinement and its trigger first. Check the combination on the fine schedule too.
   N's slack of 0.099 b gives no grounds to assume interactions are harmless.
3. **Common physical inner-step controls across schedules.** Do not apply 1/128, chunk/8 and 40 substeps per finer chunk.
   That refines all three integrators again while it claims to test coupling. Prefer explicit physical-time targets tied
   to the common coarse intervals. Register the odd-clock rounding, forcing boundaries, starts, carries and terminal
   truncations. Archive and compare the realized step histories, because equal ceilings do not give equal histories.
4. **What "restart-only" keeps.** Keep the coarse coupling updates, the contact and far-field updates, the source fields
   and the coarse-boundary bookkeeping fixed while the host's restart boundaries change. State how source integrals,
   pending transfers, host state and the step carry survive the subdivision. If carry or boundary truncation also change,
   name the arm for that combination.
5. **Successive schedules.** Keep coarse→half and half→quarter if a refinement trend is claimed. Recompute all items and
   signed differences. S1 and S2 are context once the inner settings change, and S2 stays a candidate, not a reference.
6. **Event localization now.** Leave the coupling unchanged while observation is refined; an added observation time must
   not become a coupling update. Verify that it changes no number. Register the first-crossing and censoring rules. The
   paired brackets must be narrow enough to decide against the event budget. The 15 unresolved items on R, N and Q (E1
   depletion rows 0–2, E2 depletion rows 0–11) enter the next decision criteria by name. A point-time "within budget" is
   not resolved timing accuracy.

H2's tolerance: ×0.01 is a supported candidate for S2's configuration as tested. The next registration fixes one tolerance
across the compared arms and checks its sensitivity on the intended fine configuration. ×0.001 is a reasonable choice. This
package shows neither that it has converged nor that it is necessary.

Unchanged: no physical construction change, no claim of better physics, no adoption.

### 9.7 My errors (named by the review)

- **W″'s gate not enforced.** The amendment made M40's reconciliation part of W″'s gate. My driver recorded it and gated
  on the identity alone, in three places. U5 and U13 tested the identity, and no test tied a failed reconciliation to a
  consumer. The landed readings stand because the reconciliations pass, not because the gate held.
- **`n_cap_att`** built with the `n_cap` filter, and U2 written to match it.
- **The dry proposal convention.** I built and tested the restored dry proposals deliberately, but I did not correct
  §9-3's wording to match.
- **The meter's power gate.** `stage_M` had a `deviation` argument that it never used, and `main` did not pass one.
- **Wording:** "each arm is one twofold step"; "as S1 did" for R; "margin" for N's value; "essentially none"; the
  Newton total read as H2's accepted cost; ×0.01 extended to future fine arms; "43 %, charging" without "at launch".
