# W4b-2i — the inner time integrators at a fixed schedule, and the host tolerance on the fine schedule (2026-10-29)

**Prereg:** `docs/plans/2026-10-29-W4b-2i-inner-integrators-prereg.md` (`ee4c4e4`), amended before the build on Codex's prereg
review (§9, `854cba4`; integration record `validation/sanity/W4b-2i_prereg_review_integration__2026-10-29.md`). §8 deviations 1
(`05b4b29`) and 2 (`c7cf807`), each logged before its launch.

**Build:** tests `a15184e` (U1–U16, all failing before the code), code `650e483` (M40, M41′, M42, `parflow/cases/w4b2i.py`).

**Archive:** `~/parflow-runs/w4b2i/`: `W4b2i_B.json`, `W4b2i_Wpp.json`, `W4b2i_{R,N,Q,H2}.json`, `W4b2i_M_{R,N,Q,H2}.json` (+
`M_<arm>_meter.npz`), `W4b2i_E.json`, `W4b2i_gates.json`, the run directories. Read only: `~/parflow-runs/w4b2v/` (the bases W′ and
S2, `W4b2v_E.json`) and W4b-2v's own read-only sources. Every number below is read from these files.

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
- The event timing that W′'s own output grid cannot resolve stays unresolved: 15 paired brackets on R, N and Q (§3.3).
- No physical construction, physics claim or adoption follows.

## 1. Conduct

- **The power** (`pmset -g batt`, read by the driver before each launch and recorded in each stage JSON):
  - B started on battery (56 %) under §8 deviation 1, on Arik's "please proceed now; I'll plug in the computer shortly", and
    ended on battery.
  - W″ started on battery (36 %) under deviation 2 and ended on AC.
  - R, N, Q and H2 started and ended on AC (43 %, charging). Each deviation was committed before its launch.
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
- **N's 80 accepted step tables equal the failure-free clock's on every chunk** (673 steps, as printed). The cap was effective
  as registered: no chunk takes a larger step than W′'s largest (§9-2). N's sub-model counts are W′'s.
- **Q's host and sub-model counts are W′'s.** Its booked wet roles differ by one march (1,192 contact, 21 replays).
- **H2's accepted host steps equal S2's 1,193.** The tighter tolerance cost Newton iterations (8,389), not steps.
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

## 5. What it feeds (each Arik's call; §9-6)

Every arm reads "within budget", so §9-6's first outcome applies. The options, each its own registration:
1. **A combined inner arm** (R, N and Q at once on K_fo's schedule), before W′'s inner settings are treated as adequate for a
   coupling-only comparison. Interactions are the open question this package cannot close. N's 0.90 b margin on the depth rows
   is the closest any arm came to its budget.
2. **A restart-only arm** (coarse coupling updates kept, the host's restart boundaries changed), if a coupling-specific claim is
   needed. S1 does not isolate restarts.
3. **Then the coupling-interval package** (W4b-2v record §15.5 step 4). Its fine arms can run at ×0.01 on this evidence (H2),
   with the caveat of §0.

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

## 8. Sources

- Stage JSONs and logs: `~/parflow-runs/w4b2i/` (`stage_<x>.log`, `stage_<x>.out`).
- The readers: `parflow/cases/w4b2i.py` (`same_identity`, `m40_reconcile`, `m40_summary`, `arm_items`, `attribution`, `clock`,
  `rung2_of`, `arm_acceptance`); W4b-2v's readers by import (`categorize`, `package_reading`, `events_of`, `paired_bracket`,
  `accepted_steps`, `arm_acceptance`, `arm_info`, `read_status`).
- The constructions: `network/pids_network/exchange/radial.py` (`StepLog`, `march_fields`), `network/pids_network/sidecar/coupler.py`
  (`substep_record`, `_m40_*`, `m40_arrays`), `network/pids_network/sidecar/parflow_host.py` (`max_step_frac`),
  `parflow/cases/w4b_ladder.py` (`run_coupled(substep_record=, host_max_step_frac=, network_substeps=)`, `coupler_for(substeps=)`).
